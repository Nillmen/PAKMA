library PAKMATH;
{$C FIXED PRELOAD PERMANENT}
{$B-,F-,I-,R-,S-,V-}

{$R pakmath.res}

function arctan2__intern(Y, X: extended): extended; assembler;
asm
FLD Y
FLD X
FPATAN
FWAIT
end;

function arctan2__(y, x:real): real; export;
begin
  arctan2__ := arctan2__intern(y, x);
end;

exports arctan2__;
begin
end.