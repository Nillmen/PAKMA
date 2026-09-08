# Testprogramm für PASCL-Interpreter
#
# $Revision: 1.18 $
#

errors := 0;

println( "==== PASCL interpreter test suite ====" );
println();
println( "Version: $Revision: 1.18 $" );
println();

println( "---- print()/println() ----" );

println( "Hello world" );
print( "This ", "should ", "be " );
println( "on ", "one ", "line " );
println( "This should occupy\ntwo lines" );

println( "---- if statement ----" );

if 1 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- inc/dec function  ----" );

x := 1; inc( x, 2 ); dec( x );
if x=2 then
  println( "Success" );
else begin
  println( "FAILED. Error report untrustworthy!" );
  errors := 1;
end

println( "---- defined() function ----" );

x := 0;
if defined( x ) and not defined( _undefined_variable_ ) then
  println( "Success" );
else begin
  println( "FAILED" ); inc( errors );
end

println( "---- assignment ----" );

result := 1;
if result then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- simple expression ----" );

result := sin(1.5)**2+cos(1.5)**2;
if result=1.0 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- operator preceedence ----" );

result := 1 + 10/2 + 2 + 2*3*(3-2);
if result=14 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- floating point ----" );

x := 31.415e-1; y := 3.1415;
result := abs( x-y );
if result<1e-8 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- for loop benchmark ----" );

loops := 1000000;
t1 := time();
for i:=1 to loops do begin end
t2 := time();
if i=loops then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end
print( "Time per loop [microsec]: " ); println( real(t2-t1)/1000/loops*1000000 );

println( "---- while loop benchmark ----" );

loops := 1000000;
t1 := time();
i := 0;
while i<loops do begin
  inc( i );
end
t2 := time();
if i=loops then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end
print( "Time per loop [microsec]: " ); println( real(t2-t1)/1000/loops*1000000 );

println( "---- loop loop benchmark ----" );

loops := 1000000;
t1 := time();
i := 0;
loop begin
  if i>=loops then break;
  inc( i );
end
t2 := time();
if i=loops then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end
print( "Time per loop [microsec]: " ); println( real(t2-t1)/1000/loops*1000000 );

println( "---- for-in loop benchmark ----" );

a := { 24, -1, 8, , -3 };
result := 0;
for i in push( a, 2 ) do begin
  result += i;
end
if result=30 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- prime numbers ----" );

result := 0;
count := 0;
for i:=1000 to 2000 do begin
  found:=1;
  for j:=2 to sqrt(i) do begin
    if i%j=0 then
      found:=0;
  end
  if found then begin
    result := result + 1;
    print( i );
    count := count+1;
    if ( count>=8 ) then begin
      println();
      count := 0;
    end else
      print( " " );
  end
end
println();
if result=135 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- break/continue ----" );

result := 0;
for i:=1 to 20 do begin
  if i>10 then break;
  if i=5 then continue;
  result := result + i;
end
if result=50 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- case statement ----" );

result := 0;
for i:=1 to 10 do begin
  case i of
    1: inc( result, 2 );
    2: begin dec( result ); end
    3: result := result + 5;
    else
      inc( result );
  end
end

if result=13 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- array data type ----" );
count := 20;
a := 0;
for i:=0 to count-1 do
  a[i] := int( count-i );
# bubble sort
swap := 1;
while swap do begin
  swap := 0;
  for i:=0 to int( a )-2 do begin
    if a[i]>a[i+1] then begin
      tmp := a[i+1];
      a[i+1] := a[i];
      a[i] := tmp;
      swap := 1;
    end; 
  end;
end;
result := int( a[0]*100 )+a[-1];

if result=120 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- stack data type ----" );
a := 0;
for i:=1 to 3 do
  push( a, i*3 );
push( a, "Hello world!" );
result := 0;
while a do
  result := int( result*10 + pop( a ) );

if result=963 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- array construction and cloning ----" );
a := { 10, { 20, 30 }, 40 };
b := a;
if a[1][0]=20 then result := 1; else result := 0;
a[1][0] := 99;
if b[1][0]=99 then inc( result );
b := 'a;
a[1][0] := 20;
if (b[1][0]=99) and (a[1][0]=20) then inc( result );
if result=3 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end

println( "---- vector operations ----" );
a := { 10, 0, 30 };
b := { 30, 0, -10 };
if a*b=0 then result := 1; else result := 0;
b := a + { 10, 10, 10 };
if b*{ 1, 1, 1 }=70 then inc( result );
b := -a;
if a-a=a+b then inc( result );
if result=3 then println( "Success" ); else begin println( "FAILED" ); inc( errors ); end


println( "==== error report ====" );

if errors=0 then
  println( "Congratulations! No errors!" );
else begin
  print( errors ); println( " errors!" );
end
