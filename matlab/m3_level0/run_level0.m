function run_level0(inputPath, scenariosPath, outputDirectory)
%RUN_LEVEL0 MATLAB-authoritative descriptive calculations for fixed scenarios.
% Input must be produced by scripts/m3_level0_interchange.py prepare.
% Does not accept labels, fit parameters or read any M2 artifact/budget file.
input=jsondecode(fileread(inputPath));
definitions=jsondecode(fileread(scenariosPath));
if string(input.version)~="1.0.0" || string(definitions.version)~="1.0.0"
    error('m3l0:Version','Unsupported interchange version.');
end
if ~isequal(sort(fieldnames(input)),sort({'version';'dataset_sha256';'row_ids';'raw';'fixture'}))
    error('m3l0:Input','Unexpected interchange fields.');
end
if ~strcmp(input.dataset_sha256,'de0ea69da1efaab8b9655ffed828547d10dd68c1fb8c6e0163e6a988def393a6')
    error('m3l0:Input','Unexpected dataset identity.');
end
if ~isequal(input.row_ids(:),(1:11934)')
    error('m3l0:Input','Expected preserved full-grid row order.');
end
if isfolder(outputDirectory) || isfile(outputDirectory)
    error('m3l0:Exists','Output directory must be new.');
end
% Validate all scenarios/inputs before creating any output directory.
results=cell(numel(definitions.scenarios),1);
for k=1:numel(results)
    results{k}=m3l0.calculate(input.raw,definitions.scenarios(k));
    if results{k}.row_count~=11934
        error('m3l0:Input','Predictor count does not match row IDs.');
    end
end
mkdir(outputDirectory);
summary.version='1.0.0'; summary.dataset_sha256=input.dataset_sha256;
summary.row_count=11934; summary.matlab_version=version;
summary.scope='exploratory_complete_grid_descriptions_no_fitting_no_plant_validation';
summary.undefined_encoding='JSON null; per-quantity reason and invalid counts retained';
for k=1:numel(results)
    r=results{k}; record.scenario=r.scenario;
    record.units=r.units;
    for name=fieldnames(r.value)'
        key=name{1}; v=r.value.(key); finite=isfinite(v); values=v(finite);
        stat.finite_count=sum(finite); stat.invalid_count=sum(~finite);
        if isempty(values), stat.minimum=NaN; stat.maximum=NaN; stat.mean=NaN;
        else, stat.minimum=min(values); stat.maximum=max(values); stat.mean=mean(values);
        end
        reasons=unique(r.reason.(key));
        stat.reason_counts=struct;
        for j=1:numel(reasons)
            stat.reason_counts.(char(reasons(j)))=sum(r.reason.(key)==reasons(j));
        end
        record.statistics.(key)=stat;
    end
    for name=fieldnames(r.flag)'
        record.flag_counts.(name{1})=sum(r.flag.(name{1}));
    end
    summary.scenarios(k)=record;
end
% Independent synthetic hand-reference fixture round trip, separate from grid.
fixtureResult=m3l0.calculate(input.fixture,definitions.scenarios(1));
m3l0.write_json_new(fullfile(outputDirectory,'summary.json'),summary);
m3l0.write_json_new(fullfile(outputDirectory,'interchange-result.json'),fixtureResult);
fprintf('Level 0: %d rows, %d fixed scenarios; descriptive outputs only.\n',11934,numel(results));
end
