unit fCassyEinstellungen;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
	StdCtrls, Spin, Buttons, msutils, pakmessx, pakglob, cassyserial;

type
	TCassySEinstellungenForm = class(TForm)
		cAutoCassyS: TCheckBox;
		GroupBox1: TGroupBox;
		rUSB: TRadioButton;
		rSeriell: TRadioButton;
		lComPort: TLabel;
		eComPort: TSpinEdit;
		bok: TButton;
		babbrechen: TButton;
		bTest: TSpeedButton;
    procedure rUSBClick(Sender: TObject);
    procedure bokClick(Sender: TObject);
    procedure bTestClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
	private
		Position_Gesetzt: Boolean;
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  CassySEinstellungenForm: TCassySEinstellungenForm;

implementation

uses pakmain;

{$R *.DFM}

procedure TCassySEinstellungenForm.rUSBClick(Sender: TObject);
begin
	lComPort.Enabled := rSeriell.Checked;
	eComPort.Enabled := rSeriell.Checked;
end;

procedure TCassySEinstellungenForm.bokClick(Sender: TObject);
begin
	pakmessx.AutoCassyS := cAutoCassyS.Checked;
	pakmessx.CassySUSB := rUSB.Checked;
	pakmessx.CassySComPort := eComPort.Value;
	WriteIniString('PAKMA.ini', 'AutoCassyS', booleanToString(cAutoCassyS.Checked));
	WriteIniString('PAKMA.ini', 'CassySUSB', booleanToString(rUSB.Checked));
	WriteIniString('PAKMA.ini', 'CassySComPort', stri(eComPort.value));
end;

procedure TCassySEinstellungenForm.bTestClick(Sender: TObject);
var CassyDriver: TCassySerial;
		InitCassyOK: Boolean;
		CassyCounter, Zaehler: Integer;

	function InitCassyNr(CassyPos: Integer): Boolean;
	var
		zaehler2: Longint;
	begin
		InitCassyNr := True;
		if CassyDriver.CASSYs[CassyPos] = cNone then
		begin
			if CassyPos = 1 then
			begin
				InitCassyNr := False;
				MessageDlg('An diesem Anschluﬂ konnte kein CASSY-S-Ger‰t gefunden werden!', mtError, [mbOK], 0);
			end;
			exit;
		end;
		if CassyDriver.CASSYs[CassyPos] <> cSensor then
		begin
			InitCassyNr := False;
			MessageDlg('Das CASSY-S-Ger‰t an der Position ' + stri(CassyPos) + ' wird von ' + PAKMAName + ' nicht unterst¸tzt! Bitte schlieﬂen Sie ein Sensor-CASSY-S an Position ' + stri(CassyPos) + ' an.', mtError, [mbOK], 0);
			exit;
		end;
		Inc(CassyCounter);
	end;

begin
	InitCassyOK := True;
	CassyCounter := 0;
	CassyDriver := TCassySerial.Create(nil);
	CassyDriver.USB := rUSB.Checked;
	if not rUSB.Checked then CassyDriver.CommPort := 'COM' + stri(eComPort.Value);
	for zaehler := 1 to pakmessx.max_cassy do if InitCassyOK then InitCassyOK := InitCassyNr(zaehler);
	CassyDriver.Free;
	if InitCassyOK then
		if CassyCounter > 1 then MessageDlg('An diesem Anschluﬂ wurden ' + stri(CassyCounter) + ' CASSY-S-Ger‰te gefunden.', mtInformation, [mbOK], 0)
		else MessageDlg('An diesem Anschluﬂ wurde 1 CASSY-S-Ger‰t gefunden.', mtInformation, [mbOK], 0);
end;

procedure TCassySEinstellungenForm.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
	  Left := (PakmaForm.Width - Width) div 2 + PakmaForm.Left;
	  Top := (PakmaForm.Height - Height) div 2 + PakmaForm.Top;
	end;
	cAutoCassyS.Checked := pakmessx.AutoCassyS;
	rUSB.Checked := pakmessx.CassySUSB;
	rSeriell.Checked := not pakmessx.CassySUSB;
	eComPort.value := pakmessx.CassySComPort;
end;

end.
