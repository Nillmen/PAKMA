// ============================================================================
// lib/pakma_events.inc - Thu vien ham su kien muc cao cho PyPAKMA (PASCL thuan)
// Nguyen tac:
//   1. Chi dung thoi gian mo phong `t`/`dt` va `timed` (ket qua tat dinh).
//   2. Ham kiem tra tra ve 1 (true) / 0 (false), KHONG tu goi `break` ho noi goi.
//   3. Khong doi engine; dung truc tiep bang `include "lib/pakma_events.inc";`.
// ============================================================================

sub _pakma_cmp( lhs, op, rhs )
begin
  if op = ">" then return lhs > rhs;
  if op = ">=" then return lhs >= rhs;
  if op = "<" then return lhs < rhs;
  if op = "<=" then return lhs <= rhs;
  if op = "<>" or op = "!=" then return lhs <> rhs;
  return lhs = rhs;
end

// 1. Cho gia tri widget thay doi (thay 4 dong while)
sub waitChanged( w )
begin
  local v0 := w.getValue();
  while w.getValue() = v0 do timed begin
  end;
  return w.getValue();
end

// 2. Cho gia tri widget dat dieu kien (op: ">", ">=", "<", "<=", "=", "<>")
sub waitValue( w, op, target )
begin
  while not _pakma_cmp( w.getValue(), op, target ) do timed begin
  end;
  return w.getValue();
end

// 3. Doi chu luan phien giua s1 va s2 moi lan goi
sub toggleText( w, s1, s2 )
begin
  if w.getText() = s1 then begin
    w.setText( s2 );
    return s2;
  end else begin
    w.setText( s1 );
    return s1;
  end;
end

// 4. Kiem tra va cham hinh hoc (AABB) giua 2 widget -> 1 neu cham, 0 neu khong
sub collided( a, b )
begin
  local dx := abs( a.getCenterX() - b.getCenterX() );
  local dy := abs( a.getCenterY() - b.getCenterY() );
  local hw := ( a.getWidth() + b.getWidth() ) / 2.0;
  local hh := ( a.getHeight() + b.getHeight() ) / 2.0;
  if dx <= hw and dy <= hh then return 1;
  return 0;
end

// 5. Kiem tra khoang cach tam < nguong dist -> 1 neu gan, 0 neu xa
sub near( a, b, dist )
begin
  local dx := a.getCenterX() - b.getCenterX();
  local dy := a.getCenterY() - b.getCenterY();
  if sqrt( dx * dx + dy * dy ) < dist then return 1;
  return 0;
end

// 6. Lam mo mau dan tu alpha 255 -> 0 trong `seconds` giay (theo dt & timed)
sub fade( w, r, g, b, seconds )
begin
  local step_dt := 0.05;
  if defined( dt ) and dt > 0 then step_dt := dt;
  local steps := int( seconds / step_dt );
  if steps < 1 then steps := 1;
  local i := 0;
  while i <= steps do timed begin
    local alpha := int( 255 * (1.0 - i / steps) );
    if alpha < 0 then alpha := 0;
    w.setColor( r, g, b, alpha );
    i := i + 1;
  end;
  return 1;
end

// 7. Nhap nhay mau giua (r1,g1,b1) va (r2,g2,b2) theo chu ky `seconds` cua t
sub pulse( w, r1, g1, b1, r2, g2, b2, seconds )
begin
  local period := seconds;
  if period <= 0 then period := 0.5;
  local cur_t := 0;
  if defined( t ) then cur_t := t;
  local phase := int( cur_t / period ) mod 2;
  if phase = 0 then w.setColor( r1, g1, b1, 255 );
  else w.setColor( r2, g2, b2, 255 );
  return phase;
end

// 8. Stamp dinh ky moi `seconds` giay theo bien thoi gian mo phong `t`
sub stampEvery( w, seconds )
begin
  local interval := seconds;
  if interval <= 0 then interval := 0.1;
  local cur_t := 0;
  if defined( t ) then cur_t := t;
  local last_t := w.getAttr( "~last_stamp_t" );
  if not defined( last_t ) or (cur_t - last_t) >= interval - 0.000001 then begin
    w.stamp();
    w.setAttr( "~last_stamp_t", cur_t );
    return 1;
  end;
  return 0;
end

// 9. Chi hien `target`, an toan bo danh sach `all_widgets` (vd: { <W1>, <W2>, <W3> })
sub showOnly( target, all_widgets )
begin
  local n := len( all_widgets );
  local i := 0;
  while i < n do begin
    local item := all_widgets[i];
    item.setVisible( 0 );
    i := i + 1;
  end;
  target.setVisible( 1 );
  return 1;
end
