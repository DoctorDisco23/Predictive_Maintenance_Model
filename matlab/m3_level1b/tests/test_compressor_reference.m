function tests=test_compressor_reference
tests=functiontests(localfunctions);
end
function setupOnce(~)
root=fileparts(fileparts(mfilename('fullpath')));
addpath(root,fullfile(root,'..','m3_level1a'),fullfile(root,'..','m3_level0'));
end
function testHandReference(t)
o=compressor_reference(300,1e5,128e5,.8,1005,1.4,1430,'independent_reference');
verifyEqual(t,o.ideal_T2_K,1200,'AbsTol',1e-10);
verifyEqual(t,o.predicted_T2_K,1425,'AbsTol',1e-10);
verifyEqual(t,o.predicted_work_J_kg,1130625,'AbsTol',1e-7);
verifyEqual(t,o.temperature_residual_K,5,'AbsTol',1e-10);
verifyEqual(t,o.apparent_eta,900/1130,'AbsTol',1e-12);
end
function testAgreementWithFrozenEquations(t)
o=compressor_reference(300,1e5,8e5,.8,1005,1.4);
c=m3l1a.component('compressor',300,1e5,8e5,.8,1005,1.4);
verifyEqual(t,o.predicted_T2_K,c.Tout);
root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
s=jsondecode(fileread(fullfile(root,'m3_level0','scenarios-v1.json'))); s=s.scenarios(1);
raw=struct('T1',300,'T2',o.predicted_T2_K,'P1',1,'P2',8,'GTT',1,'GTn',60,'mf',.1);
a=m3l0.calculate(raw,s);
verifyEqual(t,a.value.eta_c_apparent,.8,'AbsTol',1e-12);
verifyEqual(t,a.value.w_c_J_kg,o.predicted_work_J_kg,'AbsTol',1e-7);
end
function testMonotonicityAndDimensions(t)
a=compressor_reference(300,1e5,4e5,.8,1005,1.4);
b=compressor_reference(300,1e5,8e5,.8,1005,1.4);
c=compressor_reference(320,1e5,8e5,.8,1005,1.4);
d=compressor_reference(300,1e5,8e5,.9,1005,1.4);
e=compressor_reference(300,1e5,8e5,.8,2010,1.4);
verifyGreaterThan(t,b.predicted_T2_K,a.predicted_T2_K);
verifyGreaterThan(t,b.predicted_work_J_kg,a.predicted_work_J_kg);
verifyGreaterThan(t,c.predicted_T2_K,b.predicted_T2_K);
verifyGreaterThan(t,c.predicted_work_J_kg,b.predicted_work_J_kg);
verifyLessThan(t,d.predicted_T2_K,b.predicted_T2_K);
verifyLessThan(t,d.predicted_work_J_kg,b.predicted_work_J_kg);
verifyEqual(t,e.predicted_T2_K,b.predicted_T2_K);
verifyEqual(t,e.predicted_work_J_kg,2*b.predicted_work_J_kg);
% cp [L^2/s^2/K] times rise [K] gives work [L^2/s^2].
verifyEqual(t,[0,2,-2,-1]+[0,0,0,1],[0,2,-2,0]);
end
function testResidualIndependence(t)
for origin={'same_observation','unverified'}
    a=compressor_reference(300,1e5,8e5,.8,1005,1.4,650,origin{1});
    verifyTrue(t,isnan(a.temperature_residual_K));
end
a=compressor_reference(300,1e5,8e5,.8,1005,1.4,650,'independent_reference');
b=compressor_reference(300,1e5,8e5,.8,1005,1.4,655,'independent_reference');
verifyEqual(t,a.predicted_T2_K,b.predicted_T2_K);
verifyEqual(t,b.temperature_residual_K-a.temperature_residual_K,5,'AbsTol',1e-12);
verifyNotEqual(t,a.apparent_eta,b.apparent_eta);
end
function testLimitsAndObservationFlags(t)
a=compressor_reference(300,1e5,1e5,.8,1005,1.4,300,'independent_reference');
verifyEqual(t,a.predicted_T2_K,300); verifyEqual(t,a.predicted_work_J_kg,0);
verifyTrue(t,isnan(a.apparent_eta));
a=compressor_reference(300,1e5,8e5,.8,1005,1.4,301,'independent_reference');
verifyGreaterThan(t,a.apparent_eta,1);
verifyEqual(t,a.observation_status,'apparent_efficiency_above_one');
a=compressor_reference(300,1e5,8e5,.8,1005,1.4,290,'independent_reference');
verifyLessThan(t,a.observed_work_J_kg,0); verifyTrue(t,isnan(a.apparent_eta));
end
function testInvalidInputs(t)
verifyError(t,@()compressor_reference(300,1e5,.5e5,.8,1005,1.4),'m3l1a:Domain');
verifyError(t,@()compressor_reference(300,1e5,8e5,1.1,1005,1.4),'m3l1a:Domain');
verifyError(t,@()compressor_reference(300,1e5,8e5,.8,1005,1.4,NaN),'m3l1b:Observation');
verifyError(t,@()compressor_reference(300,1e5,8e5,.8,1005,1.4,650,'fitted'),'m3l1b:Origin');
end
function testTemperatureInterpretations(t)
a=compressor_reference(300,1e5,8e5,.8,1005,1.4,650,'independent_reference');
b=compressor_reference(573.15,1e5,8e5,.8,1005,1.4,923.15,'independent_reference');
verifyEqual(t,a.observed_work_J_kg,b.observed_work_J_kg,'AbsTol',1e-7);
verifyGreaterThan(t,b.apparent_eta,a.apparent_eta);
verifyNotEqual(t,b.temperature_residual_K,a.temperature_residual_K);
end
