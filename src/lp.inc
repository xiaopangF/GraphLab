// Included in Solver. Each edge uv gives two edges uL-vR and vL-uR.
// A maximum matching and alternating reachability give a minimum cover.
bool augment(int v,Mask active,Mask& seen,std::array<int,128>& mate){
    for(Mask t=g.adj[v]&active;t;t&=t-1){
        int w=first(t);
        if(seen&bit(w)) continue;
        seen|=bit(w);
        if(mate[w]<0 || augment(mate[w],active,seen,mate)){
            mate[w]=v;
            return true;
        }
    }
    return false;
}
bool lpKernel(Mask& s,int& k,Mask& take){
    std::array<int,128> mate;
    mate.fill(-1);
    Mask reachL=s, reachR=0;
    for(Mask t=s;t;t&=t-1){
        Mask seen=0;
        if(augment(first(t),s,seen,mate)) reachL^=bit(first(t));
    }
    Mask queue=reachL;
    while(queue){
        int v=first(queue);
        queue&=queue-1;
        for(Mask t=g.adj[v]&s&~reachR;t;t&=t-1){
            int w=first(t);
            reachR|=bit(w);
            if(mate[w]>=0 && !(reachL&bit(mate[w]))){
                reachL|=bit(mate[w]);
                queue|=bit(mate[w]);
            }
        }
    }
    Mask left=s&~reachL;
    Mask ones=left&reachR;
    take|=ones;
    k-=sizeOf(ones);
    st.forced+=sizeOf(ones);
    s=left^reachR;
    return sizeOf(s)<=2*k;
}
