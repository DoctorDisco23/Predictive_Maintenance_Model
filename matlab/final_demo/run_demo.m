function results=run_demo(outputDirectory)
%RUN_DEMO Five bounded cases, base MATLAB only, no UCI access or training.
% Run from repo root: addpath('matlab/final_demo'); run_demo('outputs/run01');
if nargin~=1 || isfolder(outputDirectory) || isfile(outputDirectory)
    error('closure:Output','Supply a NEW output directory.');
end
here=fileparts(mfilename('fullpath'));
addpath(here,fullfile(here,'..','m3_level1b'),fullfile(here,'..','m3_level1a'));
eta0=.8; gamma=1.4; cp=1005; T1=300*ones(12,1);
ratios=repmat([2;4;8],4,1);
% Fixed bounded perturbation, not a sampled or calibrated noise distribution.
noise_K=.2*[1;-1;0;-1;0;1;0;1;-1;1;0;-1];
names={'nominal','degradation_only','sensor_bias_only','combined_fault','identifiability_failure'};
etas=[.8,.76,.8,.76,.76]; biases=[0,0,8,8,8];
results=struct('scope','synthetic_compressor_only','matlab_version',version, ...
    'eta_reference',eta0,'gamma',gamma,'cp_J_kgK',cp, ...
    'noise_description','fixed +/-0.2 K perturbations, not stochastic validation');
fig=figure('Visible','off','Position',[40,40,1400,900]);
cleanup=onCleanup(@()close(fig)); tiledlayout(2,3,'TileSpacing','compact');
metrics=cell(5,13);
for k=1:5
    ratio=ratios; if k==5, ratio(:)=8; end
    physical=zeros(size(T1)); nominal=physical;
    for j=1:numel(T1)
        a=compressor_reference(T1(j),1e5,ratio(j)*1e5,etas(k),cp,gamma);
        n=compressor_reference(T1(j),1e5,ratio(j)*1e5,eta0,cp,gamma);
        physical(j)=a.predicted_T2_K; nominal(j)=n.predicted_T2_K;
    end
    observed=physical+biases(k)+noise_K;
    e=estimate_compressor(T1,ratio,observed,gamma);
    q=T1.*expm1(((gamma-1)/gamma)*log(ratio));
    eta_no_bias=1/(q\(observed-T1));
    bias_only=mean(observed-nominal);
    no_bias_reconstruction=T1+q/eta_no_bias;
    bias_only_reconstruction=nominal+bias_only;
    c=struct('name',names{k},'ratio',ratio,'T1_K',T1,'observed_T2_K',observed, ...
        'true_physical_T2_K',physical,'true_eta',etas(k),'true_bias_K',biases(k), ...
        'fixed_noise_K',noise_K,'estimate',e,'true_efficiency_loss',eta0-etas(k), ...
        'estimated_efficiency_loss',eta0-e.eta,'eta_absolute_error',abs(e.eta-etas(k)), ...
        'bias_absolute_error_K',abs(e.bias_K-biases(k)), ...
        'physical_T2_RMSE_K',sqrt(mean((e.physical_T2_K-physical).^2)), ...
        'measurement_RMSE_K',sqrt(mean(e.residual_K.^2)), ...
        'nominal_RMSE_K',sqrt(mean((observed-nominal).^2)), ...
        'no_bias_eta',eta_no_bias,'no_bias_RMSE_K',sqrt(mean((observed-no_bias_reconstruction).^2)), ...
        'bias_only_bias_K',bias_only,'bias_only_RMSE_K',sqrt(mean((observed-bias_only_reconstruction).^2)));
    results.cases(k)=c;
    metrics(k,:)={names{k},e.identifiable,e.eta,e.bias_K,c.eta_absolute_error, ...
        c.bias_absolute_error_K,c.physical_T2_RMSE_K,c.measurement_RMSE_K, ...
        c.nominal_RMSE_K,c.no_bias_RMSE_K,c.bias_only_RMSE_K,e.condition_number,e.status};
    nexttile; plot(observed,'ko','DisplayName','Synthetic measurement'); hold on;
    plot(physical,'b-','DisplayName','True physical T2');
    if e.identifiable
        plot(e.physical_T2_K,'c--','DisplayName','Estimated physical T2');
        plot(e.reconstructed_T2_K,'r--','DisplayName','Measurement reconstruction');
    end
    title(strrep(names{k},'_',' ')); xlabel('Prescribed observation index'); ylabel('T2 (K)'); grid on;
    if k==1, legend('Location','best','FontSize',7); end
end
nexttile;
bar([[results.cases(1:4).nominal_RMSE_K]',[results.cases(1:4).no_bias_RMSE_K]', ...
    [results.cases(1:4).bias_only_RMSE_K]',[results.cases(1:4).measurement_RMSE_K]']);
set(gca,'YScale','log'); xticklabels({'Nominal','Degradation','Bias','Combined'});
ylabel('In-window measurement RMSE (K)'); grid on;
legend('Fixed nominal','Efficiency only','Bias only','Joint LS','Location','best','FontSize',7);
sgtitle('Synthetic compressor estimation - conditional recovery, no machinery validation');
mkdir(outputDirectory);
exportgraphics(fig,fullfile(outputDirectory,'estimation.png'),'Resolution',160);
t=cell2table(metrics,'VariableNames',{'Scenario','Identifiable','Eta','Bias_K','EtaError', ...
    'BiasError_K','PhysicalRMSE_K','MeasurementRMSE_K','NominalRMSE_K', ...
    'NoBiasRMSE_K','BiasOnlyRMSE_K','ScaledCondition','Status'});
writetable(t,fullfile(outputDirectory,'metrics.csv'));
fid=fopen(fullfile(outputDirectory,'results.json'),'w');
if fid<0, error('closure:Output','Cannot write results.'); end
fileCleanup=onCleanup(@()fclose(fid));
fprintf(fid,'%s\n',jsonencode(results,PrettyPrint=true));
disp(t);
end
