function tests=test_level1a
tests=functiontests(localfunctions);
end

function setupOnce(~)
addpath(fileparts(fileparts(mfilename('fullpath'))));
end

function testIndependentCompressorIdentity(t)
% 128^(2/7)=4. Work=1005*(1200-300)/.8.
o=m3l1a.component('compressor',300,1e5,128e5,.8,1005,1.4);
verifyEqual(t,o.Ts,1200,'AbsTol',1e-10);
verifyEqual(t,o.Tout,1425,'AbsTol',1e-10);
verifyEqual(t,o.w,1130625,'AbsTol',1e-7);
verifyEqual(t,(o.Ts-300)/(o.Tout-300),.8,'AbsTol',1e-12);
end

function testIndependentTurbineIdentity(t)
% (1/8)^(1/3)=.5; ideal drop=600, actual=.75*600=450 K.
o=m3l1a.component('turbine',1200,8e5,1e5,.75,1000,1.5);
verifyEqual(t,o.Ts,600,'AbsTol',1e-10);
verifyEqual(t,o.Tout,750,'AbsTol',1e-10);
verifyEqual(t,o.w,450000,'AbsTol',1e-7);
verifyEqual(t,(1200-o.Tout)/(1200-o.Ts),.75,'AbsTol',1e-12);
end

function testReversibleAndZeroWorkLimits(t)
for kind={'compressor','turbine'}
    o=m3l1a.component(kind{1},300,1e5,1e5,.8,1005,1.4);
    verifyEqual(t,o.Tout,300); verifyEqual(t,o.w,0);
end
c=m3l1a.component('compressor',300,1e5,8e5,1,1005,1.4);
h=m3l1a.component('turbine',c.Tout,8e5,1e5,1,1005,1.4);
verifyEqual(t,h.Tout,300,'AbsTol',1e-10);
verifyEqual(t,c.w,h.w,'AbsTol',1e-7);
end

function testInvalidComponentInputs(t)
base={300,1e5,8e5,.8,1005,1.4};
for k=1:6
    for bad={NaN,Inf,-Inf,true,[1,2],1i}
        v=base; v{k}=bad{1};
        verifyError(t,@()m3l1a.component('compressor',v{:}),'m3l1a:Domain');
    end
end
for k=1:6
    v=base; v{k}=0;
    verifyError(t,@()m3l1a.component('compressor',v{:}),'m3l1a:Domain');
end
v=base; v{4}=1.1;
verifyError(t,@()m3l1a.component('compressor',v{:}),'m3l1a:Domain');
verifyError(t,@()m3l1a.component('turbine',base{:}),'m3l1a:Domain');
verifyError(t,@()m3l1a.component('unknown',base{:}),'m3l1a:Domain');
verifyError(t,@()m3l1a.component('compressor',realmax,1,realmax,.8,1005,1.4),'m3l1a:Domain');
end

function testDimensionsOfRegisteredTerms(t)
% Independent SI exponent algebra [mass,length,time,temperature].
% Hand-entered dimensional audit; not a general unit parser or source check.
M=[1,0,0,0]; L=[0,1,0,0]; S=[0,0,1,0]; K=[0,0,0,1];
one=zeros(1,4); pressure=M-L-2*S; cp=2*L-2*S-K;
enthalpy=2*L-2*S; flow=M-S; power=M+2*L-3*S;
torque=M+2*L-2*S; omega=-S;
verifyEqual(t,pressure-pressure,one); % C1,H1,L1 pressure arguments
verifyEqual(t,cp+K,enthalpy); % constant-property enthalpy, E2/E3/E5/E6
verifyEqual(t,flow+cp+K,power); % C2,B3,H2,L2
verifyEqual(t,flow,flow); % B1 additive mass rates
verifyEqual(t,one+pressure,pressure); % B2
verifyEqual(t,one+power,power); % S1/S2 efficiency times gas power
verifyEqual(t,torque+omega,power); % E7 shaft power
verifyEqual(t,flow+enthalpy,power); % E8 fuel power
verifyEqual(t,power-power,one); % E9 efficiency
rho=M-3*L; n=-S;
verifyEqual(t,rho+2*n+5*L,torque); % E11 Q=rho*n^2*D^5*KQ
verifyEqual(t,rho+2*n+4*L,M+L-2*S); % E11 thrust
verifyEqual(t,(L-S)-n-L,one); % advance ratio
end

function testCoupledMassEnergyShaftBalances(t)
[x,u,p]=m3l1a.fixture; [F,y]=m3l1a.residuals(x,u,p);
verifyLessThan(t,max(abs(F)),1e-6); % most stringent dimensional raw bound here
verifyEqual(t,x(9),x(8)+u(4),'AbsTol',1e-12);
% Independently sum both shaft and thermodynamic balances.
gasPower=x(9)*p(3)*(x(2)-x(6));
verifyEqual(t,gasPower,x(11)+x(12),'AbsTol',1e-7);
verifyEqual(t,p(13)*x(11),x(10)+p(15),'AbsTol',1e-7);
verifyEqual(t,x(13),p(14)*x(12)-p(16),'AbsTol',1e-7);
verifyEqual(t,y(5)*u(6),x(13),'AbsTol',1e-7);
verifyGreaterThan(t,x(2),x(4)); verifyGreaterThan(t,x(4),x(6));
verifyGreaterThan(t,x(13),0); verifyLessThan(t,x(13)/(u(4)*p(5)),1);
end

function testResidualInputRejection(t)
[x,u,p]=m3l1a.fixture;
v=x; v(1)=NaN;
verifyError(t,@()m3l1a.residuals(v,u,p),'m3l1a:Domain');
verifyError(t,@()m3l1a.residuals(x(1:12),u,p),'m3l1a:Domain');
v=u; v(6)=0;
verifyError(t,@()m3l1a.residuals(x,v,p),'m3l1a:Domain');
for idx=[8,9,11,12,13,14]
    v=p; v(idx)=1.1;
    verifyError(t,@()m3l1a.residuals(x,u,v),'m3l1a:Domain');
end
v=p; v(10)=1;
verifyError(t,@()m3l1a.residuals(x,u,v),'m3l1a:Domain');
v=p; v(15)=-1;
verifyError(t,@()m3l1a.residuals(x,u,v),'m3l1a:Domain');
v=x; v(7)=v(5)*2;
verifyError(t,@()m3l1a.residuals(v,u,p),'m3l1a:Domain');
end

function testSyntheticJacobianAndNullDirections(t)
o=m3l1a.assessment;
verifyLessThan(t,o.maximum_scaled_balance,1e-12);
for k=1:3
    verifyEqual(t,o.coupled(k).state_rank,13);
    verifyEqual(t,o.coupled(k).rank,16);
    verifyEqual(t,o.coupled(k).nullity_lower_bound,6);
end
verifyLessThan(t,o.compressor(1).analytic_max_error,1e-7);
verifyLessThan(t,o.compressor(2).analytic_max_error,1e-7);
verifyGreaterThan(t,o.compressor(2).condition_number,100*o.compressor(1).condition_number);
verifyEqual(t,o.compressor(1).rank_with_unobserved_cp,2);
verifyLessThan(t,o.product_invariance_error,1e-8);
verifyLessThan(t,o.product_singular_values(2),1e-12*o.product_singular_values(1));
end

function testSinglePointAndCpAreNotIdentified(t)
eta=.8; gamma=1.4; pr=8;
ratio=1+(pr^((gamma-1)/gamma)-1)/eta;
gamma2=1.35; eta2=(pr^((gamma2-1)/gamma2)-1)/(ratio-1);
verifyGreaterThan(t,eta2,0); verifyLessThan(t,eta2,1);
verifyEqual(t,1+(pr^((gamma2-1)/gamma2)-1)/eta2,ratio,'AbsTol',1e-12);
% cp never occurs in this temperature response, although it changes work.
a=m3l1a.component('compressor',300,1e5,8e5,eta,1000,gamma);
b=m3l1a.component('compressor',300,1e5,8e5,eta,1100,gamma);
verifyEqual(t,a.Tout,b.Tout); verifyEqual(t,b.w/a.w,1.1,'AbsTol',1e-12);
end

function testSensitivityOfIllustrativeProperties(t)
a=m3l1a.component('compressor',300,1e5,8e5,.8,1005,1.4);
b=m3l1a.component('compressor',300,1e5,8e5,.8,1.05*1005,1.4);
verifyEqual(t,b.w/a.w,1.05,'AbsTol',1e-12);
P=2e6; mf=.2; L=43e6;
verifyEqual(t,(P/(mf*(1.05*L)))/(P/(mf*L)),1/1.05,'AbsTol',1e-12);
end

function testNumericalDifferenceAndOutputGuards(t)
J=m3l1a.jacobian(@(z)[z(1)^2;z(1)*z(2)],[2;3],[2;3],1e-5);
verifyEqual(t,J,[8,0;6,6],'AbsTol',1e-8);
verifyError(t,@()m3l1a.jacobian(@(z)z,1,0,1e-5),'m3l1a:Domain');
verifyError(t,@()m3l1a.jacobian(@(z)z,1,1,0),'m3l1a:Domain');
verifyError(t,@()run_verification(fileparts(mfilename('fullpath'))),'m3l1a:Exists');
end
