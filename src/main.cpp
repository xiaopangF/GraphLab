#include "solver.hpp"
#include <iostream>
#include <chrono>
#include <iomanip>
using namespace std;
int main(int argc,char**argv) try {
    if(argc<3 || argc>5) throw runtime_error("graph MODE K|min [rules 0..7] [repetitions]");
    string mode=argv[1],budget=argv[2];
    vector<string> modes={"edge","max","min","random","neighbor","look","cvd","pair","raw","single","pack","lp","tie","measure","clique","both"};
    if(find(modes.begin(),modes.end(),mode)==modes.end()) throw runtime_error("invalid mode");
    auto number=[](string x){
        if(x.empty()||x.find_first_not_of("0123456789")!=string::npos) throw runtime_error("invalid integer");
        return stoi(x);
    };
    int rules=argc>=4?number(argv[3]):7,reps=argc>=5?number(argv[4]):1;
    int n,m;
    if(!(cin>>n>>m)||n<0||n>128||m<0||m>n*(n-1)/2||rules>7||!reps) throw runtime_error("bad header/options");
    Graph g(n);
    for(int i=0,u,v;i<m;i++){
        if(!(cin>>u>>v)||u<1||v<1||u>n||v>n||u==v||(g.adj[u-1]&bit(v-1))) throw runtime_error("invalid edge");
        g.add(u-1,v-1);
    }
    string extra;
    if(cin>>extra) throw runtime_error("extra input");
    Solver solver(g,mode,rules);
    int k=budget=="min"?n:number(budget);
    if(k>n) throw runtime_error("K must be in 0..n");
    if(budget=="min"){
        int lo=-1;
        while(lo+1<k){
            int mid=(lo+k)/2;
            if(solver.solve(mid)) k=mid; else lo=mid;
        }
    }
    bool ok=false; vector<double> times;
    for(int i=0;i<reps;i++){
        auto start=chrono::steady_clock::now();
        ok=solver.solve(k);
        times.push_back(chrono::duration<double,micro>(chrono::steady_clock::now()-start).count());
    }
    sort(times.begin(),times.end());
    auto s=solver.st;
    cout<<"{\"k\":"<<k<<",\"yes\":"<<ok<<",\"nodes\":"<<s.nodes<<",\"depth\":"<<s.depth
        <<",\"root_n\":"<<s.rootN<<",\"root_k\":"<<s.rootK<<",\"forced\":"<<s.forced
        <<",\"probes\":"<<s.probes<<",\"us\":"<<fixed<<setprecision(3)<<times[reps/2]<<",\"vertices\":[";
    for(Mask t=solver.answer;t;t&=t-1) cout<<(t==solver.answer?"":",")<<first(t)+1;
    cout<<"]}\n";
} catch(const exception& e){ cerr<<e.what()<<"\n"; return 2; }
