function [x,u,t] = fixture
%FIXTURE Invented algebraic reference, NOT an original-plant operating point.
% Properties are explicitly illustrative; see specification source register.
% t: ca,ga,cg,gg,L,hf,Tr,ec,eb,db,eH,eL,emH,emL,lossH,lossL.
t=[1005;1.4;1150;1.33;43e6;0;298.15;.8;.98;.04;.86;.88;.99;.98;1e4;2e4];
u=[300;1e5;8e5;.2;800;300]; % T1,p1,p2,mf,omega_g,omega_o
ma=10; mg=ma+u(4);
T2=u(1)*(1+((u(3)/u(2))^((t(2)-1)/t(2))-1)/t(8));
Pc=ma*t(1)*(T2-u(1)); p3=(1-t(10))*u(3);
T3=t(7)+(ma*t(1)*(T2-t(7))+u(4)*(t(6)+t(9)*t(5)))/(mg*t(3));
PH=(Pc+t(15))/t(13); T4=T3-PH/(mg*t(3));
p4=p3*(1-(T3-T4)/(t(11)*T3))^(t(4)/(t(4)-1));
p5=105000;
T5=T4*(1-t(12)*(1-(p5/p4)^((t(4)-1)/t(4))));
PL=mg*t(3)*(T4-T5); Po=t(14)*PL-t(16);
x=[T2;T3;p3;T4;p4;T5;p5;ma;mg;Pc;PH;PL;Po];
end
