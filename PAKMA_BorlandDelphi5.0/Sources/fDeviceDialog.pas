unit fDeviceDialog;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, messcom, Spin, ExtCtrls, CPortCtl;

type
  TDeviceDialog = class(TForm)
    bok: TButton;
    Label10: TLabel;
    eAliasName: TEdit;
    GroupBox1: TGroupBox;
    Label3: TLabel;
    Label4: TLabel;
    Label5: TLabel;
    Label6: TLabel;
    cbDataBits: TComboBox;
    cbStopBits: TComboBox;
    cbParity: TComboBox;
    GroupBox2: TGroupBox;
    Label7: TLabel;
    Label9: TLabel;
    eInitStr: TEdit;
    eDataFormat: TEdit;
    Label1: TLabel;
    eFirma: TEdit;
    eName: TEdit;
    Label2: TLabel;
    Panel1: TPanel;
    Label8: TLabel;
    Label11: TLabel;
    Label15: TLabel;
    babbrechen: TButton;
    Label12: TLabel;
    Label13: TLabel;
    Label14: TLabel;
    eSendStr: TEdit;
    Label16: TLabel;
    eInterval: TSpinEdit;
    cbBaudRate: TComComboBox;
    procedure Button1Click(Sender: TObject);
		procedure Button2Click(Sender: TObject);
		procedure FormShow(Sender: TObject);
		procedure eAliasNameChange(Sender: TObject);
	private
		{ Private-Deklarationen }
	public
		{ Public-Deklarationen }
		fOldAlias: String;
		fDevice: TDevice;
		function Execute(Caption: String; AliasName: String; Device: TDevice): Boolean;
	end;

var
	DeviceDialog: TDeviceDialog;

implementation

uses pakmain;

{$R *.DFM}

function Expand(S: String; Len: Integer): String;
begin
	Result := S + StringOfChar(' ', Len - Length(S));
end;

procedure TDeviceDialog.Button1Click(Sender: TObject);
begin
	with fDevice do
	begin
		Firma := eFirma.Text;
		Name := eName.Text;
		Baudrate := cbBaudRate.ItemIndex;
		StopBits := cbStopBits.ItemIndex;
		DataBits := cbDataBits.ItemIndex;
		ParityBits := cbParity.ItemIndex;
		InitStr := eInitStr.Text;
		DataFormat := eDataFormat.Text;
		SendStr := eSendStr.Text;
		Interval := StrToInt(eInterval.Text);
	end;
	SetDevice(fOldAlias, eAliasName.Text, fDevice);
	ModalResult := mrOk;
end;

procedure TDeviceDialog.Button2Click(Sender: TObject);
begin
	Close;
end;

function TDeviceDialog.Execute(Caption: String; AliasName: String; Device: TDevice): Boolean;
begin
	Self.Caption := Caption;
  eAliasName.Text := AliasName;
  with Device do
  begin
    eFirma.Text := Firma;
    eName.Text := Name;
    cbBaudRate.ItemIndex := BaudRate;
    cbStopBits.ItemIndex := StopBits;
    cbDataBits.ItemIndex := DataBits;
    cbParity.ItemIndex := ParityBits;
    eInitStr.Text := InitStr;
    eDataFormat.Text := DataFormat;
    eSendStr.Text := SendStr;
    eInterval.Text := IntToStr(Interval);
  end;
  fOldAlias := AliasName;
	fDevice := Device;
  Result := (ShowModal = mrOk);
	Device := fDevice;
	AliasName := eAliasName.Text;
end;


procedure TDeviceDialog.FormShow(Sender: TObject);
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
end;

procedure TDeviceDialog.eAliasNameChange(Sender: TObject);
begin
  bOK.Enabled := eAliasName.Text <> '';
end;

end.