#include "../src/solver.hpp"
#include <iostream>
using namespace std;
// Independent oracle: remaining components must be cliques (or singletons for VC).
bool valid(const Graph& g,Mask del,bool cluster){
    Mask rem=g.all&~del;
    while(rem){
        Mask seen=bit(first(rem)),todo=seen;
        while(todo){
            int v=first(todo); todo&=todo-1;
            todo|=g.adj[v]&rem&~seen; seen|=todo;
        }
        if(!cluster && sizeOf(seen)>1) return false;
        for(Mask t=seen;t;t&=t-1)
            if((g.adj[first(t)]&seen)!=(seen^bit(first(t)))) return false;
        rem^=seen;
    }
    return true;
}
long long checks=0,graphs=0;
void test(const Graph& g,int n){
    ++graphs;
    for(bool c:{false,true}){
        int opt=n;
        for(Mask del=0;del<=g.all;++del)
            if(sizeOf(del)<opt && valid(g,del,c)) opt=sizeOf(del);
        auto run=[&](string m,int r){
            Solver a(g,m,r);
            for(int k=0;k<=n;k++){
                ++checks;
                bool ok=a.solve(k);
                if(ok!=(opt<=k)||(ok&&((a.answer&~g.all)||sizeOf(a.answer)>k||!valid(g,a.answer,c)))){
                    cerr<<"failure "<<graphs<<" "<<m<<" "<<r<<" "<<k<<endl; exit(1);
                }
            }
        };
        if(c){run("cvd",0);run("pair",0);run("single",0);run("raw",0);run("pack",0);}
        else {
            for(int r=0;r<=7;r++) run("max",r);
            for(auto m:{"edge","random","neighbor","min","look","tie","lp","measure","clique","both"}) for(int r:{0,7}) run(m,r);
        }
    }
}
int main(){
    for(int n=0;n<=6;n++)
        for(int mask=0;mask<(1<<(n*(n-1)/2));mask++){
            Graph g(n); int b=0;
            for(int i=0;i<n;i++) for(int j=0;j<i;j++) if(mask&(1<<b++)) g.add(i,j);
            test(g,n);
        }
    mt19937 rng(20261220);
    for(int n=6;n<=11;n++) for(int rep=0;rep<40;rep++){
        Graph g(n);
        for(int i=0;i<n;i++) for(int j=0;j<i;j++) if(int(rng()%100)<10+20*(rep%5)) g.add(i,j);
        test(g,n);
    }
    Graph g(128); g.add(63,127); g.add(64,127);
    for(auto m:{"max","lp","tie","pair"}){
        Solver a(g,m);
        if(a.solve(0)||!a.solve(1)||!valid(g,a.answer,string(m)=="pair")) return 1;
    }
    cout<<"PASS "<<graphs<<" graphs, "<<checks<<" decisions, plus 128-bit boundary checks\n";
}
