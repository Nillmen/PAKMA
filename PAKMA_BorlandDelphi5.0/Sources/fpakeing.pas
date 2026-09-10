unit fpakeing;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, ComCtrls, MessCom, Buttons;

type
  TPakmaEingebegeraetForm = class(TForm)
    Label2: TLabel;
    lvGeraete: TListView;
    btnSchliesen: TButton;
    btnNeu: TSpeedButton;
    btnBearbeiten: TSpeedButton;
    btnLoschen: TSpeedButton;
    procedure btnBearbeitenClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure btnNeuClick(Sender: TObject);
    procedure btnLoschenClick(Sender: TObject);
    procedure btnSchliesenClick(Sender: TObject);
    procedure lvGeraeteSelectItem(Sender: TObject; Item: TListItem;
      Selected: Boolean);
  private
    { Private-Deklarationen }
  public
    fDevice: TDevice;
    { Public-Deklarationen }
    procedure Update;
  end;

var
  PakmaEingebegeraetForm: TPakmaEingebegeraetForm;

implementation

uses fDevicedialog, pakmain;

{$R *.DFM}

procedure TPakmaEingebegeraetForm.btnBearbeitenClick(Sender: TObject);
var 
  fAliasName: String;
begin
  if lvgeraete.Selected <> NIL then
  begin
    fDevice := GetDevice(lvgeraete.Selected.Caption);
    fAliasName := lvgeraete.Selected.Caption;
    DeviceDialog.Execute('Serielles Gerät bearbeiten', fAliasName, fDevice);
    btnBearbeiten.Enabled := False;
    btnLoschen.Enabled := False;
    Update;
  end;
end;

procedure TPakmaEingebegeraetForm.btnNeuClick(Sender: TObject);
begin
  with fDevice do
  begin
    Firma := '';
    Name := '';
    Baudrate := 0;
    StopBits := 0;
    DataBits := 0;
    ParityBits := 0;
    InitStr := '';
    DataFormat := '';
    SendStr := '';
    Interval := 0;
  end;
  DeviceDialog.Execute('Serielles Gerät hinzufügen', '', fDevice);
  btnBearbeiten.Enabled := False;
  btnLoschen.Enabled := False;
  Update;
end;

procedure TPakmaEingebegeraetForm.FormShow(Sender: TObject);
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  btnBearbeiten.Enabled := False;
  btnLoschen.Enabled := False;
  Update;
end;

procedure TPakmaEingebegeraetForm.Update;
var 
  i: Integer;
  ListItem: TListItem;
  Device: TDevice;
  S: TStringList;
begin
  lvgeraete.Items.Clear;
  S := getAllAliases;
  for i := 0 to s.Count - 1 do
  begin
    Device := GetDevice(S[i]);
    with lvGeraete.Items.Add do
    begin
      Caption := S[i];
      SubItems.Add(Device.Firma);
      SubItems.Add(Device.Name);
    end;
  end;
end;

procedure TPakmaEingebegeraetForm.btnLoschenClick(Sender: TObject);
begin
  if lvGeraete.Selected <> NIL then if MessageDlg('Wollen Sie das serielle Gerät "' + lvGeraete.Selected.Caption + '" wirklich löschen?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
    begin
      RemoveDevice(lvGeraete.Selected.Caption);
      btnBearbeiten.Enabled := False;
      btnLoschen.Enabled := False;
      Update;
    end;
end;

procedure TPakmaEingebegeraetForm.btnSchliesenClick(Sender: TObject);
begin
  Close;
end;

procedure TPakmaEingebegeraetForm.lvGeraeteSelectItem(Sender: TObject;
  Item: TListItem; Selected: Boolean);
begin
  btnBearbeiten.Enabled := lvGeraete.Selected <> NIL;
  btnLoschen.Enabled := lvGeraete.Selected <> NIL;
end;

end.