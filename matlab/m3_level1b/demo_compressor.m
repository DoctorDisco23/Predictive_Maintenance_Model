function summary=demo_compressor(outputDirectory)
%DEMO_COMPRESSOR Edit these parameters, rerun with a NEW output directory.
% Synthetic inputs only; no dataset access, fitting or physical validation.
T1=300; p1=1e5; eta_ref=.8; cp=1005; gamma=1.4;
ratios=linspace(1,12,60); inlet_K=[280,300,320];
efficiencies=linspace(.65,.95,60); perturbations_K=-20:2:20;
% Bounded illustrative epistemic ranges; not probability distributions.
Tin_bounds=[295,305]; eta_bounds=[.75,.85];
cp_bounds=[980,1030]; gamma_bounds=[1.38,1.42];
if nargin<1, error('m3l1b:Output','Supply a new output directory.'); end
if isfolder(outputDirectory) || isfile(outputDirectory)
    error('m3l1b:Exists','Output directory must be new.');
end
here=fileparts(mfilename('fullpath'));
addpath(here,fullfile(here,'..','m3_level1a'));
T=zeros(numel(ratios),3); W=T;
for j=1:3
    for k=1:numel(ratios)
        a=compressor_reference(inlet_K(j),p1,p1*ratios(k),eta_ref,cp,gamma);
        T(k,j)=a.predicted_T2_K; W(k,j)=a.predicted_work_J_kg/1000;
    end
end
ref=compressor_reference(T1,p1,8*p1,eta_ref,cp,gamma);
Te=zeros(size(efficiencies)); residual=zeros(size(perturbations_K));
for k=1:numel(efficiencies)
    a=compressor_reference(T1,p1,8*p1,efficiencies(k),cp,gamma);
    Te(k)=a.predicted_T2_K;
end
for k=1:numel(perturbations_K)
    a=compressor_reference(T1,p1,8*p1,eta_ref,cp,gamma, ...
        ref.predicted_T2_K+perturbations_K(k),'independent_reference');
    residual(k)=a.temperature_residual_K;
end
% One invented raw observation; shared Celsius offset preserves delta T.
raw_T1=300; raw_T2=650; interpretations=cell(2,1);
for k=1:2
    offset=(k-1)*273.15;
    interpretations{k}=compressor_reference(raw_T1+offset,p1,8*p1, ...
        eta_ref,cp,gamma,raw_T2+offset,'independent_reference');
end
corners=zeros(16,2); n=0;
for ti=Tin_bounds
    for e=eta_bounds
        for c=cp_bounds
            for g=gamma_bounds
                n=n+1; a=compressor_reference(ti,p1,8*p1,e,c,g);
                corners(n,:)=[a.predicted_T2_K,a.predicted_work_J_kg];
            end
        end
    end
end
summary=struct('scope','synthetic_conditional_not_physically_validated', ...
    'reference',ref,'pressure_ratios',ratios,'inlet_K',inlet_K, ...
    'outlet_K',T,'specific_work_kJ_kg',W,'efficiencies',efficiencies, ...
    'efficiency_sweep_T2_K',Te,'perturbations_K',perturbations_K, ...
    'residual_K',residual,'interpretations',{interpretations}, ...
    'bounds',struct('T1_K',Tin_bounds,'eta',eta_bounds,'cp_J_kgK',cp_bounds,'gamma',gamma_bounds), ...
    'corner_T2_K_work_J_kg',corners,'corner_min',min(corners), ...
    'corner_max',max(corners));
fig=figure('Visible','off','Position',[40,40,1600,950]);
cleanup=onCleanup(@()close(fig)); tiledlayout(2,3,'TileSpacing','compact');
nexttile; plot(ratios,T,'LineWidth',1.5); grid on;
xlabel('Pressure ratio'); ylabel('Predicted T2 (K)'); title('Inlet temperature sweep');
legend('280 K','300 K','320 K','Location','northwest');
nexttile; plot(ratios,W,'LineWidth',1.5); grid on;
xlabel('Pressure ratio'); ylabel('Specific work (kJ/kg)'); title('No airflow or power inferred');
nexttile; plot(efficiencies,Te,'LineWidth',1.5); grid on;
xlabel('Independent reference efficiency'); ylabel('Predicted T2 (K)'); title('Pressure ratio = 8');
nexttile; plot(perturbations_K,residual,'o-'); grid on;
xlabel('Observation perturbation (K)'); ylabel('Observed - reference T2 (K)'); title('Residual response, fixed reference');
nexttile; bar([interpretations{1}.predicted_T2_K,interpretations{1}.observed_T2_K; ...
    interpretations{2}.predicted_T2_K,interpretations{2}.observed_T2_K]);
xticklabels({'raw K','published Celsius'}); ylabel('Absolute T2 (K)');
legend('Predicted','Observed','Location','northwest'); title('Conditional interpretations'); grid on;
nexttile; plot(corners(:,1),corners(:,2)/1000,'o'); grid on;
xlabel('Predicted T2 (K)'); ylabel('Specific work (kJ/kg)'); title('16 bounded parameter corners');
sgtitle('Synthetic compressor reference: total states, absolute pressure, constant properties');
mkdir(outputDirectory);
exportgraphics(fig,fullfile(outputDirectory,'compressor-experiments.png'),'Resolution',150);
fid=fopen(fullfile(outputDirectory,'summary.json'),'w');
if fid<0, error('m3l1b:Output','Cannot write summary.'); end
fileCleanup=onCleanup(@()fclose(fid));
fprintf(fid,'%s\n',jsonencode(summary,PrettyPrint=true));
fprintf('Synthetic ratio 8: T2=%.6f K, work=%.6f kJ/kg\n',ref.predicted_T2_K,ref.predicted_work_J_kg/1000);
fprintf('Bounded corners: T2 %.6f..%.6f K; work %.6f..%.6f kJ/kg\n', ...
    min(corners(:,1)),max(corners(:,1)),min(corners(:,2))/1000,max(corners(:,2))/1000);
end
