function write_json_new(path, value)
%WRITE_JSON_NEW Refuse overwrites, preserve undefined quantities as JSON null.
if isfile(path), error('m3l0:Exists','Refusing to overwrite %s.',path); end
text=jsonencode(value,PrettyPrint=true,ConvertInfAndNaN=true);
[fid,message]=fopen(path,'w','n','UTF-8');
if fid<0, error('m3l0:Write','%s',message); end
cleanup=onCleanup(@()fclose(fid));
fprintf(fid,'%s\n',text);
end
