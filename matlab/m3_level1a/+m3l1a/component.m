function o = component(kind,Tin,pin,pout,eta,cp,gamma)
%COMPONENT Scalar, SI, adiabatic perfect-gas identity; synthetic use only.
% Total K, absolute total Pa, J/(kg K); positive work magnitude J/kg.
% No default properties, source-unit inference, maps or plant calibration.
v={Tin,pin,pout,eta,cp,gamma};
for k=1:numel(v)
    a=v{k};
    if ~isnumeric(a) || islogical(a) || ~isreal(a) || ~isscalar(a) || ~isfinite(a)
        error('m3l1a:Domain','Inputs must be finite real numeric scalars.');
    end
end
if Tin<=0 || pin<=0 || pout<=0 || eta<=0 || eta>1 || cp<=0 || gamma<=1
    error('m3l1a:Domain','Invalid temperature, pressure, efficiency or property.');
end
a=(gamma-1)/gamma;
if isequal(kind,'compressor') && pout>=pin
    rise=Tin*expm1(a*log(pout/pin));
    o.Ts=Tin+rise; o.Tout=Tin+rise/eta; o.w=cp*rise/eta;
elseif isequal(kind,'turbine') && pout<=pin
    drop=-Tin*expm1(a*log(pout/pin));
    o.Ts=Tin-drop; o.Tout=Tin-eta*drop; o.w=cp*eta*drop;
else
    error('m3l1a:Domain','Unknown component or incorrect pressure direction.');
end
if any(~isfinite([o.Ts,o.Tout,o.w])) || o.Tout<=0 || o.Ts<=0
    error('m3l1a:Domain','Nonfinite result or nonpositive outlet temperature.');
end
end
