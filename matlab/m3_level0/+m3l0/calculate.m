function out = calculate(raw, scenario)
%CALCULATE Conditional Level 0 indicators, not a plant forward/inverse model.
% Only seven raw predictor fields are accepted. No labels/propeller quantities.
% Numerical/domain failures are NaN with reasons; eta>1 remains visible.
m3l0.validate_scenario(scenario);
names = {'T1','T2','P1','P2','GTT','GTn','mf'};
if ~isstruct(raw) || ~isscalar(raw) || ~isequal(sort(fieldnames(raw)),sort(names(:)))
    error('m3l0:Input','Exactly T1,T2,P1,P2,GTT,GTn,mf are required.');
end
n = numel(raw.T1);
if n==0, error('m3l0:Input','Empty input is not permitted.'); end
for k=1:numel(names)
    v=raw.(names{k});
    if ~isnumeric(v) || islogical(v) || ~isreal(v) || ~isvector(v) || numel(v)~=n
        error('m3l0:Input','Each predictor must be a real numeric vector of equal length.');
    end
    raw.(names{k}) = double(v(:));
end
s=scenario;
out.version='1.0.0'; out.scenario=s; out.row_count=n;
out.units = struct('T1_K','K','T2_K','K','P1_abs_Pa','Pa','P2_abs_Pa','Pa', ...
    'torque_Nm','N*m','omega_rad_s','rad/s','delta_T_K','K','pi_c','1', ...
    'T2s_K','K','eta_c_apparent','1','w_c_J_kg','J/kg', ...
    'shaft_power_W','W','fuel_energy_W','W','eta_fuel_shaft_apparent','1');
out.value.T1_K=m3l0.convert(raw.T1,'temperature',s.temperature,'to_si');
out.value.T2_K=m3l0.convert(raw.T2,'temperature',s.temperature,'to_si');
out.value.P1_abs_Pa=m3l0.convert(raw.P1,'pressure',s.pressure,'to_si',s.pressure_reference_Pa);
out.value.P2_abs_Pa=m3l0.convert(raw.P2,'pressure',s.pressure,'to_si',s.pressure_reference_Pa);
out.value.torque_Nm=m3l0.convert(raw.GTT,'torque',s.torque,'to_si');
out.value.omega_rad_s=m3l0.convert(raw.GTn,'rotation','rpm_to_rad_s','to_si');
for name=fieldnames(out.value)'
    v=out.value.(name{1}); reason=repmat("ok",n,1);
    reason(~isfinite(v))="nonfinite_conversion";
    out.reason.(name{1})=reason;
end
[out.value.delta_T_K,out.reason.delta_T_K]=masked( ...
    out.value.T2_K-out.value.T1_K, ...
    out.value.T1_K>0 & out.value.T2_K>0,'nonpositive_temperature');
total = string(s.state)=="total_assumed";
pressureOK = total & out.value.P1_abs_Pa>0 & out.value.P2_abs_Pa>0;
[out.value.pi_c,out.reason.pi_c] = masked( ...
    out.value.P2_abs_Pa./out.value.P1_abs_Pa,pressureOK,'invalid_pressure_or_state');
thermoOK = pressureOK & out.value.T1_K>0 & out.value.T2_K>0 & out.value.pi_c>=1;
idealRise = out.value.T1_K.*expm1(((s.gamma_air-1)/s.gamma_air).*log(out.value.pi_c));
[out.value.T2s_K,out.reason.T2s_K] = masked( ...
    out.value.T1_K+idealRise,thermoOK,'invalid_compression_or_state');
[out.value.eta_c_apparent,out.reason.eta_c_apparent] = masked( ...
    idealRise./out.value.delta_T_K,thermoOK & out.value.delta_T_K>0, ...
    'invalid_compression_or_zero_temperature_rise');
[out.value.w_c_J_kg,out.reason.w_c_J_kg] = masked( ...
    s.cp_air_J_kgK.*out.value.delta_T_K,thermoOK & out.value.delta_T_K>=0, ...
    'invalid_compression_or_state');
shaftOK = string(s.shaft_pair)=="GTT_GTn_colocated_assumed" & ...
    out.value.torque_Nm>=0 & out.value.omega_rad_s>=0;
[out.value.shaft_power_W,out.reason.shaft_power_W] = masked( ...
    out.value.torque_Nm.*out.value.omega_rad_s,shaftOK,'invalid_or_unlocated_shaft');
[out.value.fuel_energy_W,out.reason.fuel_energy_W] = masked( ...
    raw.mf.*s.LHV_J_kg,raw.mf>=0,'negative_fuel_flow');
[out.value.eta_fuel_shaft_apparent,out.reason.eta_fuel_shaft_apparent] = masked( ...
    out.value.shaft_power_W./out.value.fuel_energy_W, ...
    shaftOK & out.value.fuel_energy_W>0,'invalid_shaft_or_nonpositive_fuel_energy');
% Nonfinite operands must not create seemingly usable zeros (e.g. 1/Inf).
dependent = {'pi_c',{'P1','P2'}; 'delta_T_K',{'T1','T2'}; ...
    'T2s_K',{'T1','T2','P1','P2'}; 'eta_c_apparent',{'T1','T2','P1','P2'}; ...
    'w_c_J_kg',{'T1','T2','P1','P2'}; 'shaft_power_W',{'GTT','GTn'}; ...
    'fuel_energy_W',{'mf'}; 'eta_fuel_shaft_apparent',{'GTT','GTn','mf'}};
for k=1:size(dependent,1)
    bad=false(n,1);
    for name=dependent{k,2}, bad=bad | ~isfinite(raw.(name{1})); end
    out.value.(dependent{k,1})(bad)=NaN;
    out.reason.(dependent{k,1})(bad)="nonfinite_input";
end
out.flag.eta_c_above_one = out.value.eta_c_apparent>1;
out.flag.eta_fuel_shaft_above_one = out.value.eta_fuel_shaft_apparent>1;
out.flag.state_excluded = repmat(~total,n,1);
out.flag.shaft_excluded = repmat(string(s.shaft_pair)=="unresolved_excluded",n,1);
end

function [v,reason] = masked(v,ok,message)
reason=repmat("ok",numel(v),1);
reason(~ok)=string(message);
reason(ok & ~isfinite(v))="nonfinite_result";
v(~ok | ~isfinite(v))=NaN;
end
