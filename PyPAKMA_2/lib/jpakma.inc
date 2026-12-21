include "const.inc"

# Beschreibung:
#   Test, ob ein Knopf gedrückt wurde
# Parameter:
#   Knopfwidget
# Rückgabewert:
#   false : Knopf wurde seit dem letzten Aufruf nicht gedrückt
#   true  : Knopf wurde gedrückt
sub ButtonPressed( button )
begin
  local val_1 := button.getValue(), val_2 := button.getAttr( "~prevval" );
  button.setAttr( "~prevval", val_1 );
  if defined( val_2 ) then return val_1<>val_2; else return 0;
end
