library PakCassy;

uses
	SysUtils,
	Classes;

{$R *.RES}

function GetDeviceID: ShortString;
begin
	GetDeviceID := 'CASSY-S für PAKMA';
end;

function GetVersion: Real;
begin
  GetVersion := 4.92;
end;

exports
	GetDeviceID,
	GetVersion;

end.
