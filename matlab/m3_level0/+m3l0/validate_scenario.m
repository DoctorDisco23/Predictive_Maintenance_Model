function validate_scenario(s)
%VALIDATE_SCENARIO Reject absent, unknown or scientifically incompatible inputs.
expected = {'id','version','evidence','temperature','torque','pressure', ...
    'pressure_reference_Pa','state','compressor_model','shaft_pair', ...
    'fuel_model','gamma_air','cp_air_J_kgK','LHV_J_kg'};
if ~isstruct(s) || ~isscalar(s) || ~isequal(sort(fieldnames(s)),sort(expected(:)))
    error('m3l0:Scenario','Scenario fields must exactly match version 1.0.0.');
end
textFields = expected(1:10);
textFields = setdiff(textFields,{'pressure_reference_Pa'});
textFields{end+1} = 'fuel_model';
for k = 1:numel(textFields)
    v = s.(textFields{k});
    if ~((ischar(v) && isrow(v) && ~isempty(v)) || (isstring(v) && isscalar(v) && strlength(v)>0))
        error('m3l0:Scenario','Scenario text must be nonempty scalar text.');
    end
end
if string(s.version) ~= "1.0.0" || string(s.evidence) ~= "P_conditional_not_validated"
    error('m3l0:Scenario','Unsupported version or attempted promotion to validated facts.');
end
choices = { 'temperature', ["raw_K","published_C"]; ...
    'torque', ["raw_Nm","published_kNm"]; ...
    'pressure', ["absolute_bar","gauge_bar"]; ...
    'state', ["total_assumed","static_unconverted"]; ...
    'shaft_pair', ["GTT_GTn_colocated_assumed","unresolved_excluded"] };
for k=1:size(choices,1)
    if ~ismember(string(s.(choices{k,1})),choices{k,2})
        error('m3l0:Scenario','Unknown scenario choice: %s.',choices{k,1});
    end
end
if string(s.compressor_model) ~= "adiabatic_calorically_perfect_total_enthalpy" || ...
        string(s.fuel_model) ~= "mf_LHV_only_no_other_energy_inputs_assumed"
    error('m3l0:Scenario','Unsupported physical assumption set.');
end
for name = {'pressure_reference_Pa','gamma_air','cp_air_J_kgK','LHV_J_kg'}
    v=s.(name{1});
    if ~isnumeric(v) || islogical(v) || ~isreal(v) || ~isscalar(v) || ~isfinite(v)
        error('m3l0:Scenario','Property inputs must be finite real numeric scalars.');
    end
end
if s.gamma_air<=1 || s.cp_air_J_kgK<=0 || s.LHV_J_kg<=0 || ...
        s.pressure_reference_Pa<0 || ...
        (string(s.pressure)=="gauge_bar" && s.pressure_reference_Pa<=0) || ...
        (string(s.pressure)=="absolute_bar" && s.pressure_reference_Pa~=0)
    error('m3l0:Scenario','Invalid property value or pressure reference.');
end
end
