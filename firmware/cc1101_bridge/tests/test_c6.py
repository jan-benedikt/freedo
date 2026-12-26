from pathlib import Path
import tempfile, subprocess
source=(Path(__file__).resolve().parents[1]/'cc1101_bridge.ino').read_text()
fn=source[source.index('static void serialWriteAll('):source.index('static void serialDrainOut()')]
assert 'off += sent' in fn
cpp="""
#define CONFIG_IDF_TARGET_ESP32C6 1
#define BRIDGE_NETWORK 0
#include <cstdint>
#include <cstddef>
#include <cassert>
#include <vector>
#include <atomic>
#include <cstdio>
static uint64_t clock_us=0;
uint64_t nowUs(){return clock_us;}
void esp_task_wdt_reset(){}
void vTaskDelay(int){clock_us+=1000; assert(clock_us<2000000);}
std::atomic<uint32_t> txDrops{0}, txShort{0};
struct Fake{
 int room=3, cap=3;
 std::vector<uint8_t> data;
 int availableForWrite(){return room;}
 size_t write(const uint8_t *p,size_t n){
  size_t k=n>(size_t)cap?cap:n;
  data.insert(data.end(),p,p+k);return k;
 }
} Serial;
"""+fn+"""
int main(){
 std::vector<uint8_t> msg(1028);
 for(size_t i=0;i<msg.size();i++) msg[i]=i%251;
 auto run=[&](){Serial.data.clear();serialWriteAll(msg.data(),msg.size());};
 run();assert(Serial.data==msg && !txDrops && !txShort);
 Serial.cap=1;run();assert(Serial.data==msg && txShort>0 && !txDrops);
 Serial.room=0;run();assert(clock_us==250000 && txDrops==1);
 Serial.room=32;Serial.cap=0;run();assert(clock_us==500000 && txDrops==2);
 Serial.cap=32;run();assert(Serial.data==msg && txDrops==2);
 puts("PASS normal, short, no space, zero write, recovery");
}
"""
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'probe'
 subprocess.run(['c++','-std=c++17','-x','c++','-','-o',str(p)],input=cpp,text=True,check=True)
 subprocess.run([p],timeout=5,check=True)

# Exercise the exact C6 configuration handler with fake register/interrupt I/O.
s=(Path(__file__).resolve().parents[1]/'cc1101_bridge.ino').read_text()
assert s.index('gateGdo();',s.index('static void manualReset')) < s.index('SPI.transfer(CC_SRES)')
assert s.index('gateGdo();',s.index('void setup()')) < s.index('xTaskCreatePinnedToCore(radioTask')
code="""
#define CONFIG_IDF_TARGET_ESP32C6 1
#define BRIDGE_NETWORK 0
#include <cassert>
using gpio_num_t=int;
enum {PIN_GDO0=0,PIN_GDO2=1,CC_IOCFG0=0,CC_IOCFG2=1,ESP_OK=0,ST_NOT_READY=1,ST_OK=0,CMD_CONFIGURED=15,ST_BAD_ARGS=2};
bool on[2],configured;
int reg[2]={7,0},failed=-1,result;
int ccReadReg(int n){return reg[n];}
int gpio_intr_enable(int n){if(failed==n)return 1;on[n]=true;return 0;}
void gpio_intr_disable(int n){on[n]=false;}
void sendResp(int r,void*,int){result=r;}
"""+s[s.index('static bool gdoAttached'):s.index('#endif', s.index('static bool gdoAttached'))]+"""
void run(int len=0){switch(15){
"""+s[s.index('    case CMD_CONFIGURED:'):s.index('    case CMD_LBT: {')]+"""
}}
int main(){
 gdoAttached=true;
 run();assert(configured&&on[0]&&on[1]&&!result);
 gateGdo();assert(!on[0]&&!on[1]);
 for(int i=0;i<2;++i){
 reg[i]^=1;run();assert(!configured&&!on[0]&&!on[1]&&result==1);reg[i]^=1;
 failed=i;run();assert(!configured&&!on[0]&&!on[1]&&result==1);failed=-1;
 }
 run();assert(configured&&on[0]&&on[1]&&!result);
}
"""
with tempfile.TemporaryDirectory() as d:
 subprocess.run(['c++','-std=c++17','-x','c++','-','-o',d+'/gdo'],input=code,text=True,check=True)
 subprocess.run([d+'/gdo'],check=True)
print('PASS GDO gating, register mismatch, interrupt errors, recovery')
