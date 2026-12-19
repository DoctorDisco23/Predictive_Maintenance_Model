function y = convert(x, quantity, interpretation, direction, referencePa)
%CONVERT Explicit scale conversions only; never guesses source units/stations.
% referencePa is required for gauge pressure, including reverse conversion.
arguments
    x double
    quantity (1,1) string
    interpretation (1,1) string
    direction (1,1) string {mustBeMember(direction,["to_si","from_si"])}
    referencePa (1,1) double = NaN
end
scale = 1; offset = 0;
switch quantity
    case "temperature"
        switch interpretation
            case "raw_K", offset = 0;
            case "published_C", offset = 273.15;
            otherwise, error('m3l0:Conversion','Unknown temperature hypothesis.');
        end
    case "torque"
        switch interpretation
            case "raw_Nm", scale = 1;
            case "published_kNm", scale = 1000;
            otherwise, error('m3l0:Conversion','Unknown torque hypothesis.');
        end
    case "pressure"
        scale = 1e5;
        switch interpretation
            case "absolute_bar", offset = 0;
            case "gauge_bar"
                if ~isfinite(referencePa) || referencePa <= 0
                    error('m3l0:Conversion','Gauge conversion requires positive finite referencePa.');
                end
                offset = referencePa;
            otherwise, error('m3l0:Conversion','Unknown pressure hypothesis.');
        end
    case "speed"
        if interpretation ~= "knots", error('m3l0:Conversion','Expected knots.'); end
        scale = 1852/3600;
    case "rotation"
        switch interpretation
            case "rpm_to_rad_s", scale = 2*pi/60;
            case "rpm_to_rev_s", scale = 1/60;
            otherwise, error('m3l0:Conversion','Unknown rotation conversion.');
        end
    case "fraction"
        if interpretation ~= "percent", error('m3l0:Conversion','Expected percent.'); end
        scale = 0.01;
    otherwise
        error('m3l0:Conversion','Quantity is not eligible for this converter.');
end
if direction == "to_si", y = x.*scale+offset;
else, y = (x-offset)./scale;
end
end
