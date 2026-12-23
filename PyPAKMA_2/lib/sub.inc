// Quicksort:
// das übergebene Array wird in-place sortiert

sub QSORT( array )
begin
  __QSORT( array, 0, int(a)-1 );
  return array;
end

sub __QSORT( array, lo, hi )
begin
  local l :=lo, h :=hi, tmp, pivot := array[(lo+hi)/2];

  while l<=h do begin
    while array[l]<pivot do inc( l );
    while pivot<array[h] do dec( h );
    if l<=h then begin
      tmp := array[l]; array[l] := array[h]; array[h] := tmp;
      inc( l ); dec( h );
    end
  end
  if lo<h then __QSORT( array, lo, h );
  if l<hi then __QSORT( array, l, hi );
end
