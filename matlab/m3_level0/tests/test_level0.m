function tests=test_level0
tests=functiontests(localfunctions);
end

function setupOnce(testCase)
root=fileparts(fileparts(mfilename('fullpath')));
addpath(root);
definitions=jsondecode(fileread(fullfile(root,'scenarios-v1.json')));
testCase.TestData.scenarios=definitions.scenarios;
testCase.TestData.s=definitions.scenarios(1);
testCase.TestData.raw=struct('T1',300,'T2',1425,'P1',1,'P2',128, ...
    'GTT',1000,'GTn',60,'mf',0.1);
end

function testHandCalculatedReference(t)
o=m3l0.calculate(t.TestData.raw,t.TestData.s);
% Independent arithmetic: 128^(2/7)=4, 300*4=1200,
% (1200-300)/(1425-300)=.8; 1005*1125=1,130,625 J/kg.
verifyEqual(t,o.value.pi_c,128,'AbsTol',1e-12);
verifyEqual(t,o.value.delta_T_K,1125,'AbsTol',1e-12);
verifyEqual(t,o.value.T2s_K,1200,'AbsTol',1e-10);
verifyEqual(t,o.value.eta_c_apparent,0.8,'AbsTol',1e-12);
verifyEqual(t,o.value.w_c_J_kg,1130625,'AbsTol',1e-8);
verifyEqual(t,o.value.omega_rad_s,2*pi,'AbsTol',1e-12);
verifyEqual(t,o.value.shaft_power_W,2000*pi,'AbsTol',1e-9);
verifyEqual(t,o.value.fuel_energy_W,4300000,'AbsTol',1e-8);
verifyEqual(t,o.value.eta_fuel_shaft_apparent,2000*pi/4300000,'AbsTol',1e-14);
end

function testUnitRoundTrips(t)
cases={'temperature','raw_K',0; 'temperature','published_C',0; ...
    'torque','raw_Nm',0; 'torque','published_kNm',0; ...
    'pressure','absolute_bar',0; 'pressure','gauge_bar',101325; ...
    'rotation','rpm_to_rad_s',0; 'rotation','rpm_to_rev_s',0; ...
    'speed','knots',0; 'fraction','percent',0};
for k=1:size(cases,1)
    x=[0,1,288,3560.4];
    y=m3l0.convert(x,cases{k,1},cases{k,2},'to_si',cases{k,3});
    verifyEqual(t,m3l0.convert(y,cases{k,1},cases{k,2},'from_si',cases{k,3}),x,'AbsTol',1e-10);
end
verifyEqual(t,m3l0.convert(0,'temperature','published_C','to_si'),273.15);
verifyEqual(t,m3l0.convert(1,'pressure','gauge_bar','to_si',101325),201325);
verifyEqual(t,m3l0.convert(1,'torque','published_kNm','to_si'),1000);
verifyEqual(t,m3l0.convert(1,'speed','knots','to_si'),1852/3600);
end

function testSecondHandReferenceWithPublishedUnits(t)
% Independent example: gamma=3/2 and pi=8 -> ideal ratio 2;
% 26.85 C -> 300 K, 426.85 C -> 700 K; eta=300/400=.75.
s=t.TestData.s; s.temperature='published_C'; s.torque='published_kNm';
s.gamma_air=1.5; s.cp_air_J_kgK=1000; s.LHV_J_kg=40e6;
r=struct('T1',26.85,'T2',426.85,'P1',1,'P2',8,'GTT',2,'GTn',3000,'mf',0.2);
o=m3l0.calculate(r,s);
verifyEqual(t,o.value.T2s_K,600,'AbsTol',1e-10);
verifyEqual(t,o.value.eta_c_apparent,.75,'AbsTol',1e-12);
verifyEqual(t,o.value.w_c_J_kg,400000,'AbsTol',1e-8);
verifyEqual(t,o.value.shaft_power_W,200000*pi,'AbsTol',1e-8);
verifyEqual(t,o.value.fuel_energy_W,8000000,'AbsTol',1e-8);
verifyEqual(t,o.value.eta_fuel_shaft_apparent,pi/40,'AbsTol',1e-12);
end

function testDimensionalScaling(t)
r=t.TestData.raw; s=t.TestData.s; a=m3l0.calculate(r,s);
% cp [J/kg/K]*dT [K], Q [N*m]*omega [1/s], mf [kg/s]*LHV [J/kg].
s.cp_air_J_kgK=2*s.cp_air_J_kgK; b=m3l0.calculate(r,s);
verifyEqual(t,b.value.w_c_J_kg,2*a.value.w_c_J_kg);
s=t.TestData.s; s.LHV_J_kg=2*s.LHV_J_kg; b=m3l0.calculate(r,s);
verifyEqual(t,b.value.fuel_energy_W,2*a.value.fuel_energy_W);
verifyEqual(t,b.value.eta_fuel_shaft_apparent,a.value.eta_fuel_shaft_apparent/2);
r.GTT=2*r.GTT; b=m3l0.calculate(r,t.TestData.s);
verifyEqual(t,b.value.shaft_power_W,2*a.value.shaft_power_W);
verifyEqual(t,b.units.w_c_J_kg,'J/kg'); verifyEqual(t,b.units.shaft_power_W,'W');
end

function testIsentropicAndNoCompressionLimits(t)
r=t.TestData.raw; r.T2=1200; o=m3l0.calculate(r,t.TestData.s);
verifyEqual(t,o.value.eta_c_apparent,1,'AbsTol',1e-12);
r.P2=r.P1; r.T2=r.T1; o=m3l0.calculate(r,t.TestData.s);
verifyEqual(t,o.value.T2s_K,300); verifyEqual(t,o.value.w_c_J_kg,0);
verifyTrue(t,isnan(o.value.eta_c_apparent));
verifyNotEqual(t,o.reason.eta_c_apparent,"ok");
r.GTT=0; r.GTn=0; r.mf=0; o=m3l0.calculate(r,t.TestData.s);
verifyEqual(t,o.value.shaft_power_W,0); verifyEqual(t,o.value.fuel_energy_W,0);
verifyTrue(t,isnan(o.value.eta_fuel_shaft_apparent));
end

function testHypothesesAreVisibleAndNotClipped(t)
r=t.TestData.raw; s=t.TestData.s; a=m3l0.calculate(r,s);
s.temperature='published_C'; b=m3l0.calculate(r,s);
verifyEqual(t,b.value.delta_T_K,a.value.delta_T_K,'AbsTol',1e-12);
verifyGreaterThan(t,b.value.eta_c_apparent,1);
verifyTrue(t,b.flag.eta_c_above_one);
s=t.TestData.s; s.torque='published_kNm'; b=m3l0.calculate(r,s);
verifyEqual(t,b.value.shaft_power_W,1000*a.value.shaft_power_W,'RelTol',1e-14);
verifyTrue(t,b.flag.eta_fuel_shaft_above_one);
end

function testPressureOffsetsAppliedBeforeRatio(t)
r=t.TestData.raw; s=t.TestData.s; s.pressure='gauge_bar'; s.pressure_reference_Pa=100000;
o=m3l0.calculate(r,s);
verifyEqual(t,o.value.pi_c,129/2,'AbsTol',1e-12);
end

function testExcludedStations(t)
r=t.TestData.raw; s=t.TestData.s; s.state='static_unconverted';
o=m3l0.calculate(r,s);
for name={'pi_c','T2s_K','eta_c_apparent','w_c_J_kg'}
    verifyTrue(t,isnan(o.value.(name{1})));
end
verifyEqual(t,o.value.delta_T_K,1125);
s=t.TestData.s; s.shaft_pair='unresolved_excluded'; o=m3l0.calculate(r,s);
verifyTrue(t,isnan(o.value.shaft_power_W));
verifyTrue(t,isnan(o.value.eta_fuel_shaft_apparent));
end

function testInvalidDomainsAndNonfinite(t)
for field={'T1','P1','P2','GTT','GTn','mf'}
    r=t.TestData.raw; r.(field{1})=-1; o=m3l0.calculate(r,t.TestData.s);
    if ismember(field{1},{'GTT','GTn'}), verifyTrue(t,isnan(o.value.shaft_power_W));
    elseif strcmp(field{1},'mf'), verifyTrue(t,isnan(o.value.fuel_energy_W));
    else, verifyTrue(t,isnan(o.value.eta_c_apparent));
    end
end
r=t.TestData.raw; r.P2=0.5; o=m3l0.calculate(r,t.TestData.s);
verifyTrue(t,isnan(o.value.T2s_K));
r=t.TestData.raw; r.T2=200; o=m3l0.calculate(r,t.TestData.s);
verifyTrue(t,isnan(o.value.w_c_J_kg));
for bad=[NaN,Inf,-Inf]
    r=t.TestData.raw; r.P1=bad; o=m3l0.calculate(r,t.TestData.s);
    verifyTrue(t,isnan(o.value.pi_c)); verifyEqual(t,o.reason.pi_c,"nonfinite_input");
    r=t.TestData.raw; r.GTT=bad; o=m3l0.calculate(r,t.TestData.s);
    verifyTrue(t,isnan(o.value.shaft_power_W));
end
r=t.TestData.raw; r.GTT=realmax; r.GTn=realmax;
o=m3l0.calculate(r,t.TestData.s); verifyTrue(t,isnan(o.value.shaft_power_W));
end

function testScenarioAndInputRejection(t)
s=t.TestData.s; s=rmfield(s,'gamma_air');
verifyError(t,@()m3l0.calculate(t.TestData.raw,s),'m3l0:Scenario');
for field={'gamma_air','cp_air_J_kgK','LHV_J_kg'}
    s=t.TestData.s; s.(field{1})=0;
    verifyError(t,@()m3l0.calculate(t.TestData.raw,s),'m3l0:Scenario');
end
s=t.TestData.s; s.evidence='verified';
verifyError(t,@()m3l0.calculate(t.TestData.raw,s),'m3l0:Scenario');
r=t.TestData.raw; r.kMc=1;
verifyError(t,@()m3l0.calculate(r,t.TestData.s),'m3l0:Input');
r=t.TestData.raw; r.T1=[300;400];
verifyError(t,@()m3l0.calculate(r,t.TestData.s),'m3l0:Input');
verifyError(t,@()m3l0.convert(1,'pressure','gauge_bar','to_si'),'m3l0:Conversion');
verifyError(t,@()m3l0.convert(1,'propeller_torque','kN','to_si'),'m3l0:Conversion');
end

function testVectorizedRowsAndFixedScenarios(t)
r=t.TestData.raw;
for name=fieldnames(r)', r.(name{1})=repmat(r.(name{1}),3,1); end
for k=1:numel(t.TestData.scenarios)
    o=m3l0.calculate(r,t.TestData.scenarios(k));
    verifyEqual(t,o.row_count,3);
    verifySize(t,o.value.shaft_power_W,[3,1]);
end
end

function testWritePreservesUndefinedAndRefusesOverwrite(t)
path=[tempname,'.json']; cleanup=onCleanup(@()delete(path));
m3l0.write_json_new(path,struct('undefined',NaN,'valid',1));
text=fileread(path); verifyTrue(t,contains(text,'null'));
verifyError(t,@()m3l0.write_json_new(path,struct),'m3l0:Exists');
end
