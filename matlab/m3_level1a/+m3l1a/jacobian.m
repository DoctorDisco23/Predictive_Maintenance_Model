function J = jacobian(fun,z,scale,step)
%JACOBIAN Central differences w.r.t. dimensionless coordinate z./scale.
% Caller supplies residual/output scaling in fun. No statistical covariance.
if ~isnumeric(z) || ~isreal(z) || ~isvector(z) || any(~isfinite(z)) || ...
        ~isnumeric(scale) || ~isreal(scale) || ~isvector(scale) || ...
        numel(z)~=numel(scale) || any(~isfinite(scale)) || any(scale<=0) || ...
        ~isnumeric(step) || ~isreal(step) || ~isscalar(step) || ...
        ~isfinite(step) || step<=0 || step>=1
    error('m3l1a:Domain','Invalid numerical difference coordinates.');
end
z=z(:); scale=scale(:); f=fun(z); J=zeros(numel(f),numel(z));
for k=1:numel(z)
    dz=zeros(size(z)); dz(k)=step*scale(k);
    fp=fun(z+dz); fm=fun(z-dz);
    J(:,k)=(fp(:)-fm(:))/(2*step);
end
if any(~isfinite(J),'all'), error('m3l1a:Domain','Nonfinite Jacobian.'); end
end
