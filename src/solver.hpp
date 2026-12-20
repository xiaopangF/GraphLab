#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>
#include <random>
#include <stdexcept>
#include <string>
using Mask = __uint128_t;
inline Mask bit(int i){ return Mask(1)<<i; }
inline int first(Mask s){ return std::uint64_t(s) ? __builtin_ctzll(s) : 64+__builtin_ctzll(s>>64); } // s must be nonzero
inline int sizeOf(Mask s){ return __builtin_popcountll(s)+__builtin_popcountll(s>>64); }
inline Mask low(int n){ return n==128 ? ~Mask(0) : bit(n)-1; }

struct Graph {
    Mask all;
    std::array<Mask,128> adj{};
    explicit Graph(int n): all(low(n)) {}
    void add(int i,int j){ adj[i]|=bit(j); adj[j]|=bit(i); }
    // Enumerate induced paths by their unique centre; each endpoint pair once.
    template<class Visit> void paths(Mask s,Visit visit) const {
        for(Mask t=s;t;t&=t-1){
            int c=first(t);
            for(Mask a=adj[c]&s;a;a&=a-1){
                int u=first(a);
                for(Mask b=(a&(a-1))&~adj[u];b;b&=b-1)
                    if(visit(bit(c)|bit(u)|bit(first(b)))) return;
            }
        }
    }
};
struct Stats {
    long long nodes=0, forced=0, probes=0;
    int depth=0, rootN=-1, rootK=-1;
};
struct Solver {
    const Graph& g;
    std::string mode;
    int rules; // 1 isolated, 2 leaf, 4 high degree and edge bound
    Stats st{};
    Mask answer=0;
    std::mt19937 rng{42};
    Solver(const Graph& graph,std::string m,int r=7):g(graph),mode(m),rules(r){}
    #include "lp.inc"
    #include "measure.inc"
    bool solve(int k){
        st={}; answer=0; rng.seed(42);
        return search(g.all,k,0,0);
    }
    // Keep forced vertices in take; removed isolates need no reconstruction.
    bool reduce(Mask& s,int& k,Mask& take,bool count){
        while(k>=0){
            Mask pick=0;
            int sum=0;
            for(Mask t=s;t;t&=t-1){
                int v=first(t),d=sizeOf(g.adj[v]&s);
                sum+=d;
                if(!d && (rules&1)) s^=bit(v);
                if(d==1 && (rules&2)){ pick=g.adj[v]&s; break; }
                if(d>k && (rules&4)){ pick=bit(v); break; }
            }
            if(!pick) return !(rules&4) || sum/2<=k*k;
            take|=pick; s^=pick; --k;
            if(count) ++st.forced;
        }
        return false;
    }
    int choose(Mask s,int k,int highest){
        if(mode=="measure" || mode=="both") return measuredPivot(s,highest);
        if(mode=="clique") return highest;
        if(mode=="lp" || mode=="max" || mode=="edge") return highest;
        Mask candidates=s;
        if(mode=="tie"){
            candidates=0;
            for(Mask t=s;t;t&=t-1)
                if(sizeOf(g.adj[first(t)]&s)==sizeOf(g.adj[highest]&s))
                    candidates|=bit(first(t));
            if(sizeOf(candidates)==1) return highest;
        }
        int best=-1000000,chosen=highest,seen=0;
        for(Mask t=candidates;t;t&=t-1){
            int v=first(t);
            Mask nb=g.adj[v]&s;
            int d=sizeOf(nb);
            if(!d) continue;
            if(mode=="random"){
                if(rng()%++seen==0) chosen=v;
                continue;
            }
            int score=-d;
            if(mode=="neighbor"){
                score=d;
                for(Mask q=nb;q;q&=q-1) score+=sizeOf(g.adj[first(q)]&s);
            }
            if(mode=="look" || mode=="tie"){
                score=0;
                for(Mask p:{bit(v),nb}){
                    Mask left=s&~p, dummy=0;
                    int budget=k-sizeOf(p);
                    ++st.probes;
                    if(reduce(left,budget,dummy,false)) score-=sizeOf(left);
                }
            }
            if(score>best){ best=score; chosen=v; }
        }
        return chosen;
    }
    bool search(Mask s,int k,Mask take,int depth){
        ++st.nodes; st.depth=std::max(st.depth,depth);
        if(k<0) return false;
        auto branch=[&](Mask p){
            return search(s&~p,k-sizeOf(p),take|p,depth+1);
        };
        if(mode=="cvd" || mode=="pair" || mode=="raw" || mode=="single" || mode=="pack"){
            if(!depth){ st.rootN=sizeOf(s); st.rootK=k; }
            Mask a=0,b=0,used=0,pack=0,initial=0;
            std::array<Mask,128> owner{};
            g.paths(s,[&](Mask path){
                if(!initial) initial=path;
                if(mode=="cvd"){ a=path; return true; }
                if(path&used){ a=owner[first(path&used)]; b=path; return true; }
                used|=path; pack|=bit(first(path));
                for(Mask t=path;t;t&=t-1) owner[first(t)]=path;
                return false;
            });
            // Shared pivot for a controlled 2x2 experiment.
            if(mode=="single" || mode=="pack") b=0;
            if(!a && (mode=="raw" || mode=="single")) a=initial;
            if(!a){
                if(sizeOf(pack)>k) return false;
                answer=take|pack; return true;
            }
            if(k==0) return false;
            if(!b) b=a;
            for(Mask t=a&b;t;t&=t-1) if(branch(bit(first(t)))) return true;
            for(Mask x=a&~b;x;x&=x-1)
                for(Mask y=b&~a;y;y&=y-1)
                    if(branch(bit(first(x))|bit(first(y)))) return true;
            return false;
        }
        if(!reduce(s,k,take,true)) return false;
        if(mode=="lp" && !depth){
            bool feasible=lpKernel(s,k,take);
            st.rootN=sizeOf(s); st.rootK=k;
            if(!feasible) return false;
        }
        if(!depth){ st.rootN=sizeOf(s); st.rootK=k; }
        int highest=-1,delta=0;
        for(Mask t=s;t;t&=t-1){
            int v=first(t),d=sizeOf(g.adj[v]&s);
            if(d>delta){ highest=v; delta=d; }
        }
        if(!delta){ answer=take; return true; }
        if(!k) return false;
        if(mode=="edge") return branch(bit(highest)) || branch(bit(first(g.adj[highest]&s)));
        // Paths: choose a leaf's neighbour. Cycles: any vertex can be in an optimum.
        if(delta<=2){
            while(true){
                int pick=-1;
                for(Mask t=s;t;t&=t-1){
                    int v=first(t); Mask nb=g.adj[v]&s;
                    if(sizeOf(nb)==1){ pick=first(nb); break; }
                    if(nb) pick=v;
                }
                if(pick<0){ answer=take; return true; }
                if(--k<0) return false;
                take|=bit(pick); s^=bit(pick);
            }
        }
        if((mode=="clique" || mode=="both") && cliqueReject(s,k)) return false;
        int v=choose(s,k,highest);
        return branch(bit(v)) || branch(g.adj[v]&s);
    }
};
