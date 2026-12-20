// Degree weights in hundredths. The certificate in certificate.py reads these.
static constexpr int weight[]={0,0,60,93,100};
static int W(int d){ return weight[std::min(d,4)]; }

// Tie-break only among maximum degree vertices. Evaluate the guaranteed
// decreases before reduction, not the actual cost of the child searches.
int measuredPivot(Mask s,int highest){
    int d=sizeOf(g.adj[highest]&s);
    static const auto cost=[](){
        std::array<double,12801> p{};
        p[0]=1;
        for(int i=1;i<=12800;i++) p[i]=p[i-1]/1.0025574;
        return p;
    }();
    int choice=highest;
    double best=3;
    for(Mask t=s;t;t&=t-1){
        int v=first(t);
        Mask nb=s&g.adj[v];
        if(sizeOf(nb)!=d) continue;
        int a=W(d),b=W(d);
        for(Mask z=nb;z;z&=z-1){
            int r=sizeOf(s&g.adj[first(z)]);
            a+=W(r)-W(r-1);
            b+=W(r);
        }
        double estimate=cost[a]+cost[b];
        if(estimate<best){best=estimate;choice=v;}
    }
    return choice;
}

// A partition into cliques gives a certified lower bound sum(|C|-1).
// Deterministic greedy partition. Only the bound can prune a branch.
bool cliqueReject(Mask s,int k){
    int bound=0;
    while(s){
        Mask candidates=s;
        --bound;
        while(candidates){
            int v=first(candidates);
            s^=bit(v);
            ++bound;
            candidates&=g.adj[v];
        }
        if(bound>k) return true;
    }
    return false;
}
