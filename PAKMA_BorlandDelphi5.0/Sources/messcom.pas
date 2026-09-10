//&SB1002: kleine Änderungen
//&SB1003: für Waage abgeändert

unit messcom;

interface

uses
  Classes, SysUtils, IniFiles, ExtCtrls, cport;

const
  INIFILENAME = 'devices.ini';
  DELIMITER = #255;//Das Trennzeichen für den Geräte-String

type
  TDevice = record//Ein Messgerät
    Firma: String;//Speichert den Firmannamen des Geräts
    Name: String;//die Bezeichnung des Geräts (bildet mit FName einen (hoffentlich) eindeutigen Bezeichner

    BaudRate: Integer;
    StopBits: Byte;
    DataBits: Byte;
    ParityBits: Byte;

    InitStr: String;//Ein Initialisierungsstring, der ans Gerät gesendet werden soll
    DataFormat: String;//Das Datenformat
    SendStr: String;
    Interval: Integer;
  end;
  //Evtl. noch nützlich:
  //
  //FlowControl keine/Hardware/Software
  //FSchnittstellenbetrieb - Asynchron,Volldoplex
  //FHandshake - CTS,DTR,XonXoff
  //FDataLengthVariabel - Boolean



  TComValueEvent = procedure(Value: Real48) of object;//&SB1001: geändert                                    //Tydefinition für die Callback-Prozedur - wird
  //beim Eintreffen von neuen Zeichen aufgerufen
type
  TComDevice = class(TObject)//Die Verbindung Gerät - Schnittstelle
  private
    FDevice: TDevice;//Bezeichnet das Gerät, das angeschlossen ist
    FComPort: TComPort;//Komponente, die ComPort lesen und schreiben kann
    FReadValue: Real48;//Speichert immer den aktuellen Wert
    FInputBuff: String;//In diesem String wird ein ankommender Datenblock Zeichen für Zeichen zusammengesetzt
    FTimer: TTimer;//Die Timer-Komponente für das regelmäßige Senden von SendStr
    FFlagNumber,
    FFlagMilli: Boolean;
    //Utility-Funktionen
    function KillAllSpaces(S: String): String;//Löscht alle Leerzeichen aus einem String
    function MakeNumber(S: String; Separator: Char): Real48;//Erzeugt eine Fliesskommazahl aus einem String
    //		function DecodeString(S: String) : Real48;                                   //Zerlegt den Datanblock in seine Bestandteile //&SB1003: auskommentiert
    procedure onChar(Sender: TObject; Count: Integer);//Ereignis-Prozedur, die von FComPort aufgerufen wird, wenn Zeichen angekommen sind
    procedure onTimer(Sender: TObject);
  public
    onValue: TComValueEvent;//Handler für eine CallBack-Prozedur, wird immer aufgerufen, wenn ein Wert empfangen wurde
    constructor Create(ComPort: Byte; DeviceAlias: String); reintroduce;
    destructor Destroy; reintroduce;
    procedure Init;//Sendet evtl. einen Initialisierungsstring an das Gerät
    procedure SendSendStr;
    property Value: Real48 read FReadValue;//Lesezugriff auf FReadValue
  end;

(**********************************************************
	Schnittstelle für nicht-objektorientierte Programmierung
***********************************************************)
function StringToDevice(S: String): TDevice;//Läd ein Gerät aus einem String
function DeviceToString(Device: TDevice): String;//Speichert ein Gerät in einn String
function DeviceExists(AliasName: String): Boolean;//&SB1001: neu
function GetDevice(AliasName: String): TDevice;
procedure SetDevice(OldALias: String; NewAlias: String; Device: TDevice);
procedure RemoveDevice(ALiasName: String);
function GetAllAliases: TStringList;
function SetComDevice(ComPort: Byte; DeviceAlias: String): TComDevice;//&SB1001: geändert           // Zuordnung ComPort - Gerät festlegten
function InitComDevice(ComPort: Byte): Boolean;// Jeweiligen Initialisierungsstring senden
function GetComValue(ComPort: Byte): Real48;// Wert abrufen
procedure FreeComDevices;//&SB1001: neu

implementation

uses Windows, Math, Pakmain;//&SB1001: geändert

var
  Ports: array[1..4] of TComDevice;
  IniFile: TIniFile;


(***********************
      TComDevice
 ***********************)

  // Entfernt alle Leerzeichen eines Strings
function TComDevice.KillAllSpaces(S: String): String;
var 
  i: Integer;
begin
  Result := '';
  for i := 1 to length(s) do
  begin
    if s[i] <> ' ' then Result := Result + s[i];
  end;
end;

// Wandelt einen String (evtl mit Leerzeichen) in
// eine Real48-Zahl
function TComDevice.MakeNumber(S: String; Separator: Char): Real48;
begin
  DecimalSeparator := Separator;

  try//&SB1002: neu

    Result := StrToFloat(KillAllSpaces(S));

  except 
    on EConvertError do Result := FReadValue;//&SB1003: geändert
  end;
end;

//&SB1003: auskommentiert
// Zerlegt einen String in seine relevanten Bestandteile
// je nach Gerät
(*function TComDevice.DecodeString(S: String) : Real48;
Var
	Format   : String;
	sZahl    : String;
	i        : Integer;
begin
	Format := FDevice.DataFormat;
	sZahl    := '';
	if Length(S) = Length(Format) then
	begin
		for i := 1 to length(Format) do
    begin
      Case Format[i] of
        'Z': if S[i] <> ' ' then sZahl := sZahl + S[i];                          //ZahlPuffer um Zahlzeichen erweitern
	'C': if S[i] <> #13 then begin                                           //nur, wenn der erwartete CR auf existiert, dann hat der String das richtige Format!
					Result := 0;
		Exit;
	end;
	'L': if S[i] <> #10 then begin                                           //nur, wenn der erwartete LF auf existiert, dann hat der String das richtige Format!
					Result := 0;
					Exit;
	end;
	'?': ;                                                                   //dieses Zeichen wird nicht beachtet
				else
				begin
		Result := 0;
          Exit;
				end;
			end;
		end;
	end
	else
	begin
		Result := 0;
		Exit;
	end;
	Result := MakeNumber(sZahl, '.');
end;*)

{$LONGSTRINGS ON}
procedure TComDevice.onChar(Sender: TObject; Count: Integer);
var 
  i: Integer;
  S: String;
begin
  FComPort.ReadStr(S, Count);
  for i := 1 to length(S) do
  begin
    if S[i] = ',' then S[i] := '.';//&SB1002: testweise neu
    if (S[i] in ['+', '-', '.', '0'..'9']) and not fFlagMilli then 
    begin
      FInputBuff := FInputBuff + S[i];
      fFlagNumber := True;
    end
    else if (S[i] = ' ') then 
    else if (S[i] = 'm') and fFlagNumber then 
    begin
      fFlagMilli := True;
    end

    else if FInputBuff <> '' then
    begin
      if fFlagMilli then FReadValue := MakeNumber(FInputBuff, '.') / 1000
      else FReadValue := MakeNumber(FInputBuff, '.');
      FInputBuff := '';
      fFlagNumber := False;
      fFlagMilli := False;
    end;

(*		FInputBuff := FInputBuff + s[i];
		if length(FInputBuff) = length(FDevice.DataFormat) then
		begin
			FReadValue := DecodeString(FInputBuff);
			FInputBuff := '';
			if Assigned(onValue) then OnValue(FReadValue);                             //Callback-Prozedur aufrufen, wenn sie zugewiesen wurde
		end;*)
  end;
end;

{$LONGSTRINGS OFF}


(************
		PUBLIC
 ************)
constructor TComDevice.Create(ComPort: Byte; DeviceAlias: String);
var 
  i: Integer;
begin
  if DeviceExists(DeviceAlias) then
  begin
    inherited Create;
    FComPort := TComPort.Create(NIL);
    FInputBuff := '';
    FReadValue := 0;
    FDevice := GetDevice(DeviceAlias);
    FFlagNumber := False;
    FFlagMilli := False;
    with FComPort do
    begin
      Port := 'COM' + IntToStr(ComPort);
      FComPort.BaudRate := TBaudRate(FDevice.BaudRate);
      StopBits := TStopBits(FDevice.StopBits);
      DataBits := TDataBits(FDevice.DataBits);
      Parity.Bits := TParityBits(FDevice.ParityBits);
      OnRxChar := onChar;
      FlowControl.ControlDTR := dtrEnable;
      DiscardNull := True;
      Open;
    end;
    if (FDevice.Interval <> 0) and (FDevice.SendStr <> '') then
    begin
      FTimer := TTimer.Create(NIL);
      FTimer.onTimer := onTimer;
      FTimer.Interval := FDevice.Interval;
      FTimer.Enabled := True;
    end;
  end;
end;

destructor TComDevice.Destroy;
begin
  FComPort.Connected := False;
  FComPort.Free;
  FTimer.Free;
  inherited Destroy;
end;

procedure TComDevice.Init;
begin
  //&SB1001: Connected := True bzw. Open nach SetComDevice verlagert
  if FDevice.InitStr <> '' then FComPort.WriteStr(FDevice.InitStr);
end;

procedure TcomDevice.OnTimer(Sender: TObject);
begin
  //	FInputBuff:=''; //&SB1002: neu; irgendwie muß erkannt werden, WANN eine neue Sequenz beginnt! Testweise (siehe onChar) gleich wieder auskommentiert
  SendSendStr;
end;

procedure TComDevice.SendSendStr;
begin
  if fDevice.SendStr <> '' then fComPort.WriteStr(fDevice.SendStr);
end;

(************************
 Schnittstellenfunktionen
 ************************)

// Liest die Einstellungen eines Geräts aus einer Datei
//
// ACHTUNG: Die gelesenenn Werte entsprechen keinen konkreten Zahlen,
//          sondern sind nur Indexwerte innerhalb eines Sets!!!
function StringToDevice(S: String): TDevice;
var 
  Ptr: Integer;
  D: TDevice;
begin
  with D do
  begin
    ptr := Pos(DELIMITER, S);
    Firma := Copy(S, 1, ptr - 1);
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    Name := Copy(S, 1, ptr - 1);
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    BaudRate := StrToInt(Copy(S, 1, ptr - 1));
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    StopBits := StrToInt(Copy(S, 1, ptr - 1));
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    DataBits := StrToInt(Copy(S, 1, ptr - 1));
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    ParityBits := StrToInt(Copy(S, 1, ptr - 1));
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    InitStr := Copy(S, 1, ptr - 1);
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    DataFormat := Copy(S, 1, ptr - 1);
    Delete(S, 1, ptr);
    ptr := Pos(DELIMITER, S);
    SendStr := Copy(S, 1, ptr - 1);
    Delete(S, 1, ptr);
    ptr := Length(S);
    Interval := StrToInt(Copy(S, 1, ptr));
    Delete(S, 1, ptr);
  end;
  Result := D;
end;

// Speichert die Einstellungen eines Geräts in eine Datei
//
// ACHTUNG: Die gespeicherten Werte entsprechen keinen konkreten Zahlen,
//          sondern sind nur Indexwerte innerhalb eines Sets!!!
function DeviceToString(Device: TDevice): String;
var 
  S: String;
begin
  S := '';
  with Device do
  begin
    S := Firma + DELIMITER +
      Name +DELIMITER +
      IntToStr(BaudRate) + DELIMITER +
      IntToStr(StopBits) + DELIMITER +
      IntToStr(DataBits) + DELIMITER +
      IntToStr(ParityBits) + DELIMITER +
      InitStr + DELIMITER +
      DataFormat + DELIMITER +
      SendStr + DELIMITER +
      IntToStr(Interval);
  end;
  Result := S;
end;

function DeviceExists(AliasName: String): Boolean;//&SB1001: neu
var 
  S: String;
begin
  S := IniFile.ReadString('Devices', AliasName, '');
  Result := S <> '';
end;

function GetDevice(AliasName: String): TDevice;
var 
  S: String;
begin
  S := IniFile.ReadString('Devices', AliasName, '');
  if S <> '' then Result := StringToDevice(S);
end;

procedure SetDevice(OldALias: String; NewAlias: String; Device: TDevice);
begin
	if OldAlias <> '' then IniFile.DeleteKey('Devices', OldAlias);
  IniFile.WriteString('Devices', NewAlias, DeviceToString(Device));
end;

procedure RemoveDevice(ALiasName: String);
begin
  IniFile.DeleteKey('Devices', AliasName);
end;

function GetAllAliases: TStringList;
begin
  Result := TStringList.Create();
  IniFile.ReadSection('Devices', Result);
end;

function SetComDevice(ComPort: Byte; DeviceAlias: String): TComDevice;//&SB1001: geändert
begin
  if Ports[ComPort] <> NIL then Ports[ComPort].Destroy;//&SB1002: geändert

  try//&SB1001: neu
    Ports[ComPort] := TComDevice.Create(ComPort, DeviceAlias);
    Result := Ports[ComPort];//&SB1001: neu
  except 
    on EComPort do Result := NIL;
  end;
end;

function InitComDevice(ComPort: Byte): Boolean;
begin
  if Ports[ComPort] <> NIL then Ports[ComPort].Init;//&SB1001: geändert
end;

function GetComValue(ComPort: Byte): Real48;//&SB1001: komplett geändert
begin
  if Ports[ComPort] = NIL then Result := 0
  else Result := Ports[ComPort].Value;
  //  Result:=ComPort*1000+pakmaform.serielle_werte[comport].daten[pakmaform.serielle_werte[comport].vorb_daten].anzahl;
end;

procedure FreeComDevices;//&SB1002: geändert
var 
  i: Integer;
begin
  for i := 1 to 4 do if Ports[i] <> NIL then
    begin
      Ports[i].Destroy;
      Ports[i] := NIL;
    end;
end;

var 
  i: Integer;

initialization
  IniFile := TIniFile.Create(ExtractFilePath(ParamStr(0)) + INIFILENAME);

finalization

  for i := 1 to 4 do if Ports[i] <> NIL then Ports[i].Destroy;//&SB1002: geändert

  IniFIle.Free;
end.