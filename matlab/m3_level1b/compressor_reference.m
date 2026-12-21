function o=compressor_reference(T1,p1,p2,eta_ref,cp,gamma,T2obs,eta_origin)
%COMPRESSOR_REFERENCE Conditional total-state, adiabatic perfect-gas model.
% Inputs: K, absolute Pa, absolute Pa, dimensionless, J/(kg K), dimensionless.
% Optional observation in K. eta_origin explicitly declares independence:
% 'independent_reference', 'same_observation', or 'unverified'. This is a
% caller declaration, not an automatic proof of experimental independence.
if nargin<7, T2obs=[]; end
if nargin<8, eta_origin='unverified'; end
if ~ismember(string(eta_origin),["independent_reference","same_observation","unverified"]) || ...
        ~isscalar(string(eta_origin))
    error('m3l1b:Origin','Unknown reference-efficiency origin.');
end
c=m3l1a.component('compressor',T1,p1,p2,eta_ref,cp,gamma);
o=struct('pressure_ratio',p2/p1,'ideal_T2_K',c.Ts,'predicted_T2_K',c.Tout, ...
    'predicted_work_J_kg',c.w,'reference_eta',eta_ref,'eta_origin',eta_origin);
o.observed_T2_K=NaN; o.observed_work_J_kg=NaN; o.apparent_eta=NaN;
o.temperature_residual_K=NaN; o.observation_status='not_supplied';
o.residual_status='not_supplied';
if isempty(T2obs), return; end
if ~isnumeric(T2obs) || islogical(T2obs) || ~isreal(T2obs) || ...
        ~isscalar(T2obs) || ~isfinite(T2obs) || T2obs<=0
    error('m3l1b:Observation','Observed outlet must be a finite positive scalar K.');
end
o.observed_T2_K=T2obs; o.observed_work_J_kg=cp*(T2obs-T1);
rise=T2obs-T1;
% Explicit numerical ill-conditioning guard, not a sensor-noise threshold.
o.minimum_resolved_rise_K=sqrt(eps)*max([1,T1,T2obs]);
if rise>o.minimum_resolved_rise_K && p2>p1
    o.apparent_eta=(c.Ts-T1)/rise;
    if o.apparent_eta>1
        o.observation_status='apparent_efficiency_above_one';
    else
        o.observation_status='conditionally_admissible';
    end
elseif rise<0
    o.observation_status='negative_observed_temperature_rise';
else
    o.observation_status='undefined_or_unresolved_efficiency';
end
if strcmp(eta_origin,'independent_reference')
    o.temperature_residual_K=T2obs-c.Tout;
    o.residual_status='independently_declared_reference';
else
    o.residual_status=['suppressed_',char(eta_origin)];
end
if ~isfinite(o.observed_work_J_kg) || ...
        (~isnan(o.temperature_residual_K) && ~isfinite(o.temperature_residual_K))
    error('m3l1b:Observation','Nonfinite derived observation.');
end
end
