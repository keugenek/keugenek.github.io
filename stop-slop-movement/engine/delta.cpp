// Newest to oldest. A fingerprint's future demand is max(0, delta + next demand).
// Only removals in excess of that demand can survive. File moves cancel in the same commit.
#include <bits/stdc++.h>
using namespace std;
using H=uint64_t;
struct Count {int active=0,all=0;};
using Counts=unordered_map<H,Count>;
struct Stats {int64_t lines=0,words=0,tests=0;Counts exact,masked;};
Counts need[2];
Stats now;
H put(H h,unsigned char c){return (h^c)*1099511628211ULL;}
bool word(unsigned char c){return isalnum(c)||c=='_'||c=='$'||c>=128;}
const unordered_set<string> reserved={"if","else","import","from","return","while","for","async","await","in","let","const","var","static","int","void","null","true","false","bool","new","switch","case","break","continue","public","private","try","catch","throw","class","function","fn","def","struct","package","type","this","self","do","as","end","use","default","export","interface","impl","pub","match","func","go","select","not","and","or","yield","extends","apply","super","of","with","finally","except","pass","raise","enum","namespace","using","None","True","False"};
extern "C" void addblob(const char* s,size_t n,int kind,int lang,int sign){
 unsigned char quote=0; bool block=false,triple=false,py=lang==1,sql=lang==2,hash=lang==3;
 H h=0,g=0;int w=0;
 auto emit=[&](){
  if(w){
   if(kind==1){now.lines+=sign;now.words+=sign*w;}
   if(kind==2)now.tests+=sign;
   auto& a=now.exact[h];auto& b=now.masked[g];a.all+=sign;b.all+=sign;
   if(kind==1){a.active+=sign;b.active+=sign;}
  }
  h=g=1469598103934665603ULL;w=0;
 };
 emit();
 for(size_t i=0;i<n;){
  unsigned char c=s[i],d=i+1<n?s[i+1]:0,e=i+2<n?s[i+2]:0;
  if(c=='\n'){emit();if(!triple&&quote!='`'&&!sql)quote=0;i++;continue;}
  if(block){if(c=='*'&&d=='/'){block=false;i+=2;}else ++i;continue;}
  if(quote){
   if(triple){if(c==quote&&c==d&&d==e){i+=3;quote=0;triple=false;}else ++i;continue;}
   if(!isspace(c)){h=put(h,c);if(!w){g=put(g,1);++w;}}
   if(c=='\\'&&d&&d!='\n'){h=put(h,d);i+=2;continue;}
   if(c==quote)quote=0;
   ++i;continue;
  }
  if(isspace(c)){i++;continue;}
  if(((py||hash)&&c=='#')||(sql&&c=='-'&&d=='-')||(!py&&!hash&&!sql&&c=='/'&&d=='/')){
   while(i<n&&s[i]!='\n')++i;
   continue;
  }
  if(!py&&!hash&&c=='/'&&d=='*'){block=true;i+=2;continue;}
  if(c=='"'||c=='\''||c=='`'){
   quote=c;
   if(py&&c==d&&d==e){triple=true;i+=3;continue;}
   ++w;g=put(g,1);h=put(h,c);i++;continue;
  }
  if(word(c)){
   size_t j=i;
   while(i<n&&word(s[i]))h=put(h,s[i++]);
   h=put(h,0);w++;
   if(i-j<=12 && reserved.count(string(s+j,i-j))){for(size_t k=j;k<i;k++)g=put(g,s[k]);}
   else g=put(g,isdigit(c)?1:2);
   g=put(g,0);continue;
  }
  h=put(h,c);g=put(g,c);++i;
 }
 emit();
}
extern "C" void endcommit(long long* out){
 auto digest=[](Counts& delta,Counts& f,long long& a,long long& b){
   a=b=0;
   for(auto &entry:delta){
    auto k=entry.first;auto x=entry.second;
    if(!x.all&&!x.active)continue;
    auto& y=f[k];a+=max(0,min(-x.active,-x.all));
    b+=max(0,min(-x.active-y.active,-x.all-y.all));
    y.active=max(0,y.active+x.active);y.all=max(0,y.all+x.all);
    if(y.active==0&&y.all==0)f.erase(k);
   }
 };
 out[0]=-now.lines;out[1]=-now.tests;out[2]=-now.words;
 digest(now.exact,need[0],out[3],out[4]);digest(now.masked,need[1],out[5],out[6]);
 now=Stats();
}
extern "C" void reset(){now=Stats();need[0].clear();need[1].clear();}
