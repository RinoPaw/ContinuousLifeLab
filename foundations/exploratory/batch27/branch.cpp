#include <vulkan/vulkan.h>
#include <iostream>
#include <fstream>
#include <vector>
#include <cstring>
#include <chrono>
#include <stdexcept>
#include <algorithm>
#include <cstdint>
using namespace std;
void ck(VkResult r){if(r!=VK_SUCCESS)throw runtime_error("VkResult "+to_string(r));}
using U=uint32_t;
constexpr U N=64,H=8,K=H+9*N+2,E=64;
struct Config{U W,steps,mode,ar,cr,clamp;};
U next(U&r){r^=r<<13;r^=r>>17;r^=r<<5;return r;}
vector<U> init(U W,U seed){
 vector<U>d(K*W);
 for(U w=0;w<W;w++){
  U r=seed+0x9e3779b9u*(w+1);if(!r)r=1;
  for(U i=0;i<N;i++){
   U a=next(r)%4,b=(a+1+next(r)%3)%4,j=H+9*i;
   d[j*W+w]=(a<<1)|(b<<3)|(next(r)&1);
   for(U p=1;p<=5;p++)d[(j+p)*W+w]=E;
  }d[w]=r;
 }return d;
}
void cpu(vector<U>&d,Config c){
 const int dx[]={-2,-1,-1,-1,0,0,0,0,1,1,1,2},dy[]={0,-1,0,1,-2,-1,1,2,-1,0,1,0};
 for(U w=0;w<c.W;w++){
  auto get=[&](U k)->U&{return d[k*c.W+w];};
  auto bit=[&](U i){return get(H+9*i)&1;};
  U r=get(0),t=get(1);
  auto input=[&](U i,U p){U a=get(H+9*i+1+p);return a==E?(i/8+p+t/1024)&1:bit(a);};
  for(U k=0;k<c.steps;k++,t++){
   U i=next(r)%N,j=H+9*i,g=get(j),a=input(i,0),b=input(i,1),s=input(i,2),op=(g>>(s?3:1))&3;
   U tag=get(7),dst=tag&63,port=(tag>>6)&3,tsrc=(tag>>8)&63,birth=tag>>14;
   auto logic=[&](U k){return k==0?a^b:k==1?1-(a&b):k==2?a&b:a|b;};
   U v=logic(op);
   if(tag && i==dst && port==2 && get(j+3)==tsrc && get(j+8)==birth){
    get(K-2)++;if(c.clamp){U ns=c.clamp-1;U alt=logic((g>>(ns?3:1))&3);get(K-1)+=alt!=v;v=alt;s=ns;}
   }
   get(4)+=(g&1)!=v;get(j)=(g&~1u)|v;
   if(next(r)%10000>=4000)continue;
   U p=next(r)%3,off=next(r)%12,q=next(r)%2,coin=next(r)%10000;
   U u=((int(i/8)+dx[off]+8)%8)*8+(int(i%8)+dy[off]+8)%8,ub=H+9*u,src=get(j+1+p);
   if(src==E){
    if(get(ub+4+q)!=E||get(j+1)==u||get(j+2)==u||get(j+3)==u)continue;
    get(5)++;U f=c.mode==1?(bit(u)?9:1):c.mode==2?(bit(u)!=v?9:1):5;
    if(c.mode>=3){U z=s^U(c.mode==4);f=z?8:2;}
    if(coin<min(10000u,c.ar*f/5)){get(j+1+p)=u;get(ub+4+q)=i;get(j+6+p)=t+1;get(2)++;}
   }else{
    get(6)++;U f=c.mode==1?(bit(src)?1:9):c.mode==2?(bit(src)==v?1:9):5;
    if(c.mode>=3){U z=s^U(c.mode==4);f=z?2:8;}
    if(coin<min(10000u,c.cr*f/5)){U sb=H+9*src,op=get(sb+4)==i?4:5;get(sb+op)=E;get(j+1+p)=E;get(j+6+p)=0;get(3)++;}
   }
  }get(0)=r;get(1)=t;
 }
}
void verify(const vector<U>&d,U W){
 for(U w=0;w<W;w++){auto get=[&](U k){return d[k*W+w];};U n=0;
  for(U i=0;i<N;i++){U j=H+9*i;
   for(U p=0;p<3;p++){U a=get(j+1+p),b=get(j+6+p);if(a==E){if(b)throw runtime_error("birth");continue;}
    if(a>=N||a==i||!b||b>get(1))throw runtime_error("edge");
    for(U k=p+1;k<3;k++)if(get(j+1+k)==a)throw runtime_error("duplicate");
    U sb=H+9*a;if(get(sb+4)!=i&&get(sb+5)!=i)throw runtime_error("reciprocal");
    int dx=abs(int(a/8)-int(i/8)),dy=abs(int(a%8)-int(i%8));if(min(dx,8-dx)+min(dy,8-dy)>2)throw runtime_error("locality");n++;
   }
   for(U p=4;p<=5;p++){U a=get(j+p);if(a==E)continue;if(a>=N)throw runtime_error("out");U z=H+9*a;if(get(z+1)!=i&&get(z+2)!=i&&get(z+3)!=i)throw runtime_error("out reciprocal");}
  }if(n!=get(2)-get(3))throw runtime_error("count");
 }
}
int main(int argc,char**argv){try{
 U W=argc>1?stoul(argv[1]):1024,steps=argc>2?stoul(argv[2]):2048,rounds=argc>3?stoul(argv[3]):1,mode=argc>4?stoul(argv[4]):2,ar=argc>5?stoul(argv[5]):900,cr=argc>6?stoul(argv[6]):1600,seed=argc>7?stoul(argv[7]):35001;
 bool test=argc>8&&string(argv[8])=="test";Config c{W,steps,mode,ar,cr,argc>10?U(stoul(argv[10])):0u};
 VkApplicationInfo ai{VK_STRUCTURE_TYPE_APPLICATION_INFO};ai.apiVersion=VK_API_VERSION_1_1;
 VkInstanceCreateInfo ic{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};ic.pApplicationInfo=&ai;VkInstance inst;ck(vkCreateInstance(&ic,nullptr,&inst));
 U n=0;ck(vkEnumeratePhysicalDevices(inst,&n,nullptr));vector<VkPhysicalDevice> devs(n);ck(vkEnumeratePhysicalDevices(inst,&n,devs.data()));
 VkPhysicalDevice phy=VK_NULL_HANDLE;VkPhysicalDeviceProperties prop{};
 for(auto v:devs){vkGetPhysicalDeviceProperties(v,&prop);if(prop.vendorID==0x10de&&prop.deviceType==VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU){phy=v;break;}}
 if(!phy)throw runtime_error("NVIDIA discrete GPU unavailable");
 cout<<prop.deviceName<<" W "<<W<<" steps "<<steps<<" rounds "<<rounds<<endl;
 U nq=0;vkGetPhysicalDeviceQueueFamilyProperties(phy,&nq,nullptr);vector<VkQueueFamilyProperties> qs(nq);vkGetPhysicalDeviceQueueFamilyProperties(phy,&nq,qs.data());U family=0;while(family<nq&&!(qs[family].queueFlags&VK_QUEUE_COMPUTE_BIT))family++;if(family==nq)throw runtime_error("compute queue");
 float priority=1;VkDeviceQueueCreateInfo qi{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};qi.queueFamilyIndex=family;qi.queueCount=1;qi.pQueuePriorities=&priority;
 VkDeviceCreateInfo di{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};di.queueCreateInfoCount=1;di.pQueueCreateInfos=&qi;VkDevice dev;ck(vkCreateDevice(phy,&di,nullptr,&dev));VkQueue q;vkGetDeviceQueue(dev,family,0,&q);
 VkPhysicalDeviceMemoryProperties mp;vkGetPhysicalDeviceMemoryProperties(phy,&mp);
 VkDeviceSize bytes=VkDeviceSize(K)*W*4;if(bytes>prop.limits.maxStorageBufferRange)throw runtime_error("buffer range");
 auto alloc=[&](VkBuffer&b,VkDeviceMemory&m,VkBufferUsageFlags usage,VkMemoryPropertyFlags flags){
  VkBufferCreateInfo bi{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO};bi.size=bytes;bi.usage=usage;bi.sharingMode=VK_SHARING_MODE_EXCLUSIVE;ck(vkCreateBuffer(dev,&bi,nullptr,&b));
  VkMemoryRequirements mr;vkGetBufferMemoryRequirements(dev,b,&mr);U k=0;while(k<mp.memoryTypeCount&&(!(mr.memoryTypeBits&(1u<<k))||(mp.memoryTypes[k].propertyFlags&flags)!=flags))k++;if(k==mp.memoryTypeCount)throw runtime_error("memory type");
  VkMemoryAllocateInfo mi{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO};mi.allocationSize=mr.size;mi.memoryTypeIndex=k;ck(vkAllocateMemory(dev,&mi,nullptr,&m));ck(vkBindBufferMemory(dev,b,m,0));
 };
 VkBuffer gpu,stage;VkDeviceMemory gm,sm;
 alloc(gpu,gm,VK_BUFFER_USAGE_STORAGE_BUFFER_BIT|VK_BUFFER_USAGE_TRANSFER_DST_BIT|VK_BUFFER_USAGE_TRANSFER_SRC_BIT,VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
 alloc(stage,sm,VK_BUFFER_USAGE_TRANSFER_SRC_BIT|VK_BUFFER_USAGE_TRANSFER_DST_BIT,VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT);
 VkDescriptorSetLayoutBinding binding{0,VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,1,VK_SHADER_STAGE_COMPUTE_BIT,nullptr};
 VkDescriptorSetLayoutCreateInfo li{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO};li.bindingCount=1;li.pBindings=&binding;VkDescriptorSetLayout layout;ck(vkCreateDescriptorSetLayout(dev,&li,nullptr,&layout));
 VkPushConstantRange pr{VK_SHADER_STAGE_COMPUTE_BIT,0,sizeof(Config)};VkPipelineLayoutCreateInfo pi{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO};pi.setLayoutCount=1;pi.pSetLayouts=&layout;pi.pushConstantRangeCount=1;pi.pPushConstantRanges=&pr;VkPipelineLayout pl;ck(vkCreatePipelineLayout(dev,&pi,nullptr,&pl));
 ifstream f("branch.spv",ios::binary|ios::ate);if(!f)throw runtime_error("shader file");size_t sz=f.tellg();vector<U> sp(sz/4);f.seekg(0);f.read((char*)sp.data(),sz);
 VkShaderModuleCreateInfo si{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO};si.codeSize=sz;si.pCode=sp.data();VkShaderModule sh;ck(vkCreateShaderModule(dev,&si,nullptr,&sh));
 VkComputePipelineCreateInfo ci{VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO};ci.layout=pl;ci.stage={VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO};ci.stage.stage=VK_SHADER_STAGE_COMPUTE_BIT;ci.stage.module=sh;ci.stage.pName="main";VkPipeline pipeline;ck(vkCreateComputePipelines(dev,VK_NULL_HANDLE,1,&ci,nullptr,&pipeline));
 VkDescriptorPoolSize ps{VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,1};VkDescriptorPoolCreateInfo pc{VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO};pc.maxSets=1;pc.poolSizeCount=1;pc.pPoolSizes=&ps;VkDescriptorPool pool;ck(vkCreateDescriptorPool(dev,&pc,nullptr,&pool));
 VkDescriptorSetAllocateInfo da{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO};da.descriptorPool=pool;da.descriptorSetCount=1;da.pSetLayouts=&layout;VkDescriptorSet ds;ck(vkAllocateDescriptorSets(dev,&da,&ds));
 VkDescriptorBufferInfo db{gpu,0,bytes};VkWriteDescriptorSet wr{VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET};wr.dstSet=ds;wr.descriptorCount=1;wr.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER;wr.pBufferInfo=&db;vkUpdateDescriptorSets(dev,1,&wr,0,nullptr);
 VkCommandPoolCreateInfo cp{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};cp.queueFamilyIndex=family;cp.flags=VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT;VkCommandPool commands;ck(vkCreateCommandPool(dev,&cp,nullptr,&commands));
 VkCommandBufferAllocateInfo cb{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO};cb.commandPool=commands;cb.level=VK_COMMAND_BUFFER_LEVEL_PRIMARY;cb.commandBufferCount=1;VkCommandBuffer cmd;ck(vkAllocateCommandBuffers(dev,&cb,&cmd));
 VkFenceCreateInfo fc{VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};VkFence fence;ck(vkCreateFence(dev,&fc,nullptr,&fence));
 auto begin=[&](){ck(vkResetCommandBuffer(cmd,0));VkCommandBufferBeginInfo b{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};b.flags=VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;ck(vkBeginCommandBuffer(cmd,&b));};
 auto submit=[&](){ck(vkEndCommandBuffer(cmd));VkSubmitInfo s{VK_STRUCTURE_TYPE_SUBMIT_INFO};s.commandBufferCount=1;s.pCommandBuffers=&cmd;ck(vkResetFences(dev,1,&fence));ck(vkQueueSubmit(q,1,&s,fence));ck(vkWaitForFences(dev,1,&fence,VK_TRUE,UINT64_MAX));};
 auto barrier=[&](VkPipelineStageFlags a,VkPipelineStageFlags b,VkAccessFlags x,VkAccessFlags y){VkMemoryBarrier mb{VK_STRUCTURE_TYPE_MEMORY_BARRIER};mb.srcAccessMask=x;mb.dstAccessMask=y;vkCmdPipelineBarrier(cmd,a,b,0,1,&mb,0,nullptr,0,nullptr);};
 auto initial=init(W,seed);
 if(argc>9 && string(argv[9])!="-"){
  ifstream in(argv[9],ios::binary|ios::ate);
  if(!in||uint64_t(in.tellg())!=bytes)throw runtime_error("checkpoint size");
  in.seekg(0);in.read((char*)initial.data(),bytes);if(!in)throw runtime_error("checkpoint read");
  verify(initial,W);for(U w=0;w<W;w++)if(initial[W+w]!=initial[W])throw runtime_error("mixed times");
 }
 if(uint64_t(initial[W])+uint64_t(steps)*rounds>=UINT32_MAX)throw runtime_error("time overflow");
 auto result=initial;void* mapped;ck(vkMapMemory(dev,sm,0,bytes,0,&mapped));memcpy(mapped,initial.data(),bytes);
 VkBufferCopy copy{0,0,bytes};begin();vkCmdCopyBuffer(cmd,stage,gpu,1,&copy);barrier(VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_ACCESS_TRANSFER_WRITE_BIT,VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_SHADER_WRITE_BIT);submit();
 auto start=chrono::steady_clock::now();
 for(U k=0;k<rounds;k++){
  begin();vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pipeline);vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pl,0,1,&ds,0,nullptr);vkCmdPushConstants(cmd,pl,VK_SHADER_STAGE_COMPUTE_BIT,0,sizeof(c),&c);vkCmdDispatch(cmd,(W+63)/64,1,1);
  barrier(VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT|VK_PIPELINE_STAGE_TRANSFER_BIT,VK_ACCESS_SHADER_WRITE_BIT,VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_SHADER_WRITE_BIT|VK_ACCESS_TRANSFER_READ_BIT);submit();
 }
 double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 begin();vkCmdCopyBuffer(cmd,gpu,stage,1,&copy);barrier(VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_HOST_BIT,VK_ACCESS_TRANSFER_WRITE_BIT,VK_ACCESS_HOST_READ_BIT);submit();memcpy(result.data(),mapped,bytes);
 verify(result,W);
 cout<<"GPU seconds "<<sec<<" updates "<<uint64_t(W)*steps*rounds<<" Mupdates/s "<<double(W)*steps*rounds/sec/1e6<<endl;
 if(test){
  auto a=chrono::steady_clock::now();for(U k=0;k<rounds;k++)cpu(initial,c);double cs=chrono::duration<double>(chrono::steady_clock::now()-a).count();
  if(initial!=result){for(size_t k=0;k<initial.size();k++)if(initial[k]!=result[k]){cerr<<"mismatch field "<<k/W<<" world "<<k%W<<" cpu "<<initial[k]<<" gpu "<<result[k]<<endl;break;}throw runtime_error("CPU mismatch");}
  cout<<"CPU exact match "<<result.size()<<" words; seconds "<<cs<<endl;
 }
 string name="branch_"+to_string(c.clamp)+"_"+to_string(seed)+"_"+to_string(mode)+"_"+to_string(W)+"_"+to_string(result[W])+".bin";
 ofstream out(name,ios::binary);out.write((char*)result.data(),bytes);if(!out)throw runtime_error("snapshot write");cout<<name<<endl;
 vkUnmapMemory(dev,sm);vkDestroyFence(dev,fence,nullptr);vkDestroyCommandPool(dev,commands,nullptr);vkDestroyDescriptorPool(dev,pool,nullptr);vkDestroyPipeline(dev,pipeline,nullptr);vkDestroyShaderModule(dev,sh,nullptr);vkDestroyPipelineLayout(dev,pl,nullptr);vkDestroyDescriptorSetLayout(dev,layout,nullptr);vkDestroyBuffer(dev,gpu,nullptr);vkDestroyBuffer(dev,stage,nullptr);vkFreeMemory(dev,gm,nullptr);vkFreeMemory(dev,sm,nullptr);vkDestroyDevice(dev,nullptr);vkDestroyInstance(inst,nullptr);return 0;
 }catch(const exception&e){cerr<<e.what()<<endl;return 1;}}

