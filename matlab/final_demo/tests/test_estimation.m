function tests=test_estimation
tests=functiontests(localfunctions);
end
function test_exact_hand_case(t)
% gamma=1.5 and ratios 1,8,27 yield q=0,300,600 exactly.
o=estimate_compressor([300;300;300],[1;8;27],[307;682;1057],1.5);
verifyTrue(t,o.identifiable); verifyEqual(t,o.eta,.8,'AbsTol',1e-12);
verifyEqual(t,o.bias_K,7,'AbsTol',1e-10);
verifyLessThan(t,max(abs(o.residual_K)),1e-10);
end
function test_refuse_unidentifiable(t)
o=estimate_compressor([300;300;300],[8;8;8],[607;607.2;606.8],1.4);
verifyFalse(t,o.identifiable); verifyTrue(t,isnan(o.eta));
verifyTrue(t,isnan(o.bias_K));
end
function test_invalid_inputs(t)
verifyError(t,@()estimate_compressor([300;300],[2;4],600,1.4),'closure:Dimensions');
end
