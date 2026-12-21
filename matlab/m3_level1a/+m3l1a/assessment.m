function o = assessment
%ASSESSMENT Deterministic, bounded synthetic sensitivity and local-rank checks.
[x,u,t]=m3l1a.fixture; [F,y]=m3l1a.residuals(x,u,t);
fs=[300;1e6;10;1e6;1e7;1000;1e6;1000;1e6;1e6;1e6];
ys=[300;1000;1e6;1e5;1e4];
sx=[300;1000;1e6;1000;1e6;1000;1e5;10;10;1e6;1e6;1e6;1e6];
st=[ones(7,1);1e4;2e4]; % unknown efficiencies, pressure loss, loss powers
z=[x;t(8:16)]; sz=[sx;st];
o.scope='synthetic_only_no_dataset_read_no_fitting';
o.x=x; o.u=u; o.theta=t;
o.maximum_scaled_balance=max(abs(F./fs));
o.output=y; o.fuel_to_shaft_ratio=x(13)/(u(4)*t(5));
o.difference_steps=[1e-4,1e-5,1e-6]; o.relative_rank_threshold=1e-8;
for k=1:numel(o.difference_steps)
    step=o.difference_steps(k);
    A=m3l1a.jacobian(@(v)augmented(v,u,t,fs,ys),z,sz,step);
    s=svd(A); ss=svd(A(:,1:13));
    o.coupled(k).singular_values=s;
    o.coupled(k).rank=sum(s>o.relative_rank_threshold*s(1));
    o.coupled(k).state_singular_values=ss;
    o.coupled(k).state_rank=sum(ss>o.relative_rank_threshold*ss(1));
    o.coupled(k).unknown_count=22;
    o.coupled(k).nullity_lower_bound=22-o.coupled(k).rank;
end
% eta/gamma are constant ONLY in this artificial compressor demonstration.
eta=.8; gamma=1.4;
o.compressor_pressure_ratios={[2;4;8],[1.001;1.002;1.003]};
for k=1:2
    p=o.compressor_pressure_ratios{k}; zc=[eta;gamma];
    A=m3l1a.jacobian(@(v)1+expm1(((v(2)-1)/v(2))*log(p))/v(1),zc,zc,1e-5);
    analytic=[-expm1(((gamma-1)/gamma)*log(p))/eta, ...
        exp(((gamma-1)/gamma)*log(p)).*log(p)/(eta*gamma)];
    s=svd(A);
    o.compressor(k).singular_values=s;
    o.compressor(k).condition_number=s(1)/s(end);
    o.compressor(k).analytic_max_error=max(abs(A-analytic),[],'all');
    o.compressor(k).rank_with_unobserved_cp=sum(s>1e-8*s(1));
end
% Exact non-identifiability: scale airflow up and efficiency down.
ma=[8;10;12]; w=[1e5;2e5;3e5]; em=.9; factor=1.1;
o.product_invariance_error=max(abs(ma.*w*em-(factor*ma).*w*(em/factor)));
o.product_singular_values=svd([ma.*w*em,ma.*w*em]/1e6);
end

function v=augmented(z,u,t,fs,ys)
t(8:16)=z(14:22);
[F,y]=m3l1a.residuals(z(1:13),u,t);
v=[F./fs;y./ys]; % subtracting fixed observations leaves this Jacobian unchanged
end
