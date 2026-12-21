function [F,y] = residuals(x,u,t)
%RESIDUALS Evaluate eleven symbolic balances; never solves or loads data.
% Ordered vectors, units and conditional topology: m3-level1a-spec-v1.md.
check(x,13); check(u,6); check(t,16);
x=x(:); u=u(:); t=t(:);
T2=x(1); T3=x(2); p3=x(3); T4=x(4); p4=x(5);
T5=x(6); p5=x(7); ma=x(8); mg=x(9);
Pc=x(10); PH=x(11); PL=x(12); Po=x(13);
T1=u(1); p1=u(2); p2=u(3); mf=u(4);
ca=t(1); ga=t(2); cg=t(3); gg=t(4); L=t(5); hf=t(6); Tr=t(7);
ec=t(8); eb=t(9); db=t(10); eH=t(11); eL=t(12);
emH=t(13); emL=t(14); lossH=t(15); lossL=t(16);
if any(x([1,2,3,4,5,6,7,8,9])<=0) || any(x(10:13)<0) || ...
        any(u<=0) || L<=0 || Tr<=0 || db<0 || db>=1 || ...
        any([eb,emH,emL]<=0) || any([eb,emH,emL]>1) || ...
        lossH<0 || lossL<0 || p3>p2
    error('m3l1a:Domain','Outside the forward, fuel-burning synthetic domain.');
end
c=m3l1a.component('compressor',T1,p1,p2,ec,ca,ga);
H=m3l1a.component('turbine',T3,p3,p4,eH,cg,gg);
P=m3l1a.component('turbine',T4,p4,p5,eL,cg,gg);
F=[T2-c.Tout; Pc-ma*ca*(T2-T1); mg-ma-mf; p3-(1-db)*p2; ...
    mg*cg*(T3-Tr)-ma*ca*(T2-Tr)-mf*(hf+eb*L); ...
    T4-H.Tout; PH-mg*cg*(T3-T4); T5-P.Tout; ...
    PL-mg*cg*(T4-T5); emH*PH-Pc-lossH; Po-emL*PL+lossL];
% Optimistic station/shaft pairing; p5=Pexh is NOT verified for the release.
y=[T2;T4;p4;p5;Po/u(6)];
if any(~isfinite([F;y]))
    error('m3l1a:Domain','Nonfinite residual or observation.');
end
end

function check(a,n)
if ~isnumeric(a) || islogical(a) || ~isreal(a) || ~isvector(a) || ...
        numel(a)~=n || any(~isfinite(a))
    error('m3l1a:Domain','Wrong vector size/type or nonfinite value.');
end
end
