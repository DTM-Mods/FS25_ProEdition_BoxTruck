local report={}
for _,name in ipairs({'roofSleeperPart_fh16','roofGlobetrotterXLPart_fh16','exterior'}) do
  local n=BASE[name]
  if n~=nil then
    local ok,count,v=pcall(getShapeVertexPositions,n)
    if ok and type(v)=='table' then
      local lo={1e9,1e9,1e9};local hi={-1e9,-1e9,-1e9}
      for i=1,#v,3 do
        local x,y,z=localToWorld(n,v[i],v[i+1],v[i+2]);local p={x,y,z}
        for j=1,3 do lo[j]=math.min(lo[j],p[j]);hi[j]=math.max(hi[j],p[j]) end
      end
      report[#report+1]=name..' min '..table.concat(lo,' ')..' max '..table.concat(hi,' ')
    end
  end
end
print('[CAB MEASURE] '..table.concat(report,' / '))
