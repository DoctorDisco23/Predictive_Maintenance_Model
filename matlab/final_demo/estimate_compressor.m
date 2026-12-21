function o=estimate_compressor(T1,ratio,observed_T2,gamma)
%ESTIMATE_COMPRESSOR Window-constant efficiency and outlet sensor offset.
% Synthetic demonstrator: measured inlet/pressure are assumed exact.
% T2-T1 = q/eta + b, q=T1*(ratio^((gamma-1)/gamma)-1).
validateattributes(T1,{'numeric'},{'real','finite','vector','positive'});
validateattributes(ratio,{'numeric'},{'real','finite','vector','>=',1});
validateattributes(observed_T2,{'numeric'},{'real','finite','vector','positive'});
validateattributes(gamma,{'numeric'},{'real','finite','scalar','>',1});
T1=T1(:); ratio=ratio(:); y=observed_T2(:);
if numel(T1)~=numel(ratio) || numel(y)~=numel(T1) || numel(y)<2
    error('closure:Dimensions','Need at least two matching observations.');
end
q=T1.*expm1(((gamma-1)/gamma)*log(ratio));
scale=max(1,max(abs(q))); A=[q/scale,ones(size(q))];
s=svd(A,0); o.singular_values=s; o.rank=sum(s>1e-10*s(1));
o.condition_number=s(1)/s(end); o.identifiable=o.rank==2;
o.eta=NaN; o.bias_K=NaN; o.physical_T2_K=NaN(size(y));
o.reconstructed_T2_K=NaN(size(y)); o.residual_K=NaN(size(y));
o.status='rank_deficient_no_unique_fault_separation';
if ~o.identifiable, return; end
z=A\(y-T1); reciprocal_eta=z(1)/scale;
o.eta=1/reciprocal_eta; o.bias_K=z(2);
o.physical_T2_K=T1+q*reciprocal_eta;
o.reconstructed_T2_K=o.physical_T2_K+o.bias_K;
o.residual_K=y-o.reconstructed_T2_K;
o.status='conditional_synthetic_estimate';
if ~isfinite(o.eta) || o.eta<=0 || o.eta>1
    o.status='estimated_efficiency_outside_physical_domain';
end
end
