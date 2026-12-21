function run_verification(outputDirectory)
%RUN_VERIFICATION Isolated verification; no dataset, solver or calibration.
if isfolder(outputDirectory) || isfile(outputDirectory)
    error('m3l1a:Exists','Use a new output directory.');
end
root=fileparts(mfilename('fullpath')); addpath(root);
r=runtests(fullfile(root,'tests')); assertSuccess(r);
old=runtests(fullfile(root,'..','m3_level0','tests')); assertSuccess(old);
o=m3l1a.assessment; o.matlab_version=version;
o.new_tests=struct('passed',sum([r.Passed]),'failed',sum([r.Failed]),'incomplete',sum([r.Incomplete]));
o.level0_tests=struct('passed',sum([old.Passed]),'failed',sum([old.Failed]),'incomplete',sum([old.Incomplete]));
mkdir(outputDirectory);
path=fullfile(outputDirectory,'verification.json');
fid=fopen(path,'w');
if fid<0, error('m3l1a:Output','Could not create verification output.'); end
cleanup=onCleanup(@()fclose(fid));
fprintf(fid,'%s\n',jsonencode(o,PrettyPrint=true));
fprintf('Level 1A: %d new and %d Level 0 tests passed.\n',numel(r),numel(old));
end
