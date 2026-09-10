unit MouseMeasure;

(*
 * Mausmess-Routinen für serielle Microsoft-kompatible Mäuse
 * Komponente für PAKMA vom Lehrstuhl für Didaktik der Physik, Universität Würzburg
 * (C) 2003 Sebastian Bärhausen; sebbaer@web.de
 *)

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs, Math, CPort, FTimer, Syncobjs;

const
	NO_INTERVAL = 60000;

// einfach $ vor define schreiben, um ein Messprotokoll in der Datei MausMessung.txt zu erzeugen
{$define Messprotokoll}

type
	TMouseMeasure = class(TComponent)
	private
		FByteNumber : Word;
		FComBytes : array[0..2] of Byte;
		FComPort: TComPort;
		FFifo: TList;
		FFirstMeasure: Boolean;
		FInitialized: Boolean;
		FInterval: Longint;
		FLastMeasureTime: Longint;
		FMutex: TEvent;
		FPacketNumber: Byte;
		{$ifdef Messprotokoll}
		FStringList: TStringList;
		{$endif}
		FSumX: Longint;
		FSumY: Longint;
		FTimeOffset: Longint;
		FTimer: TFastTimer;
		FNormalPacketNumber: Real;
		procedure DoComRxChar(Sender: TObject; Count: Integer);
		procedure DoTimer(Sender: TObject);
		procedure ValuesIn;
		procedure ValuesOut(var X: Integer; var Y: Integer);
		procedure SetInterval(const Value: Longint);
	public
		constructor Create(AOwner: TComponent; Interval: Longint; ComPort: Byte); reintroduce;
		destructor Destroy; override;
		function GetValues(var x: Integer; var y: Integer): Boolean;
		procedure Reset;
		property Initialized: Boolean read FInitialized;
		property Interval: Longint read FInterval write SetInterval;
	end;

procedure Register;

implementation

const
	PACKET_DURATION = 20; // 1000ms/s / (1200bit/s / 8bit / 3) = 20ms

constructor TMouseMeasure.Create(AOwner: TComponent; Interval: Longint; ComPort: Byte);
begin
	inherited Create(AOwner);
	FInterval := Math.Max(Interval, PACKET_DURATION);
	FComPort := TComport.Create(Self);
	try
		with FComPort do
		begin
			BaudRate := br1200;
			DataBits := dbSeven;
			Events := [evRxChar];
			FlowControl.FlowControl := fcCustom;
			FlowControl.ControlDTR := dtrEnable;
			FlowControl.ControlRTS := rtsEnable;
			SyncMethod := smThreadSync;
			Port := 'COM' + IntToStr(ComPort);
			OnRXChar := DoComRXChar;
			Connected := True;
			FInitialized := True;
		end;
	except on Exception do
		begin
			FComPort.Free;
			FInitialized := False;
		end;
	end;
	if Initialized then
	begin
		{$ifdef Messprotokoll}
		FStringList := TStringList.Create;
		FStringList.Add('--- Anfang ---');
		{$endif}
		FFifo := TList.Create;
		FMutex := TEvent.Create(nil, False, True, 'TMouseMeasure_FMutex' + IntToStr(ComPort));
		FTimer := TFastTimer.Create(Self);
		FTimer.OnTimer := DoTimer;
		Reset;
	end;
end;

destructor TMouseMeasure.Destroy;
var Counter: Integer;
begin
	if Initialized then
	begin
		FInitialized := False;
		{$ifdef Messprotokoll}
		FStringList.Add('--- Ende ---');
		FStringList.SaveToFile('MausMessung.txt');
		{$endif}
		FTimer.Enabled := False;
		FTimer.Free;
		FComPort.Connected := False;
		FComPort.Free;
		FMutex.Free;
		for Counter := 0 to FFifo.Count - 1 do
		begin
			Dispose(FFifo.Items[0]);
			FFifo.Delete(0);
		end;
		FFifo.Free;
		FFifo := nil;
		{$ifdef Messprotokoll}
		FStringList.Free;
		{$endif}
	end;
	inherited;
end;

procedure TMouseMeasure.DoComRxChar(Sender: TObject; Count: Integer);
var DX, DY: Integer;
		InByte: Byte;
		PacketTime: Longint;
begin
	if not FComPort.Connected or not Initialized then Exit;
	while Count > 0 do
	begin
		Dec(Count);
		FComPort.Read(InByte, 1);
		if (InByte and 64) = 64 then FByteNumber := 0;
		FComBytes[FByteNumber] := InByte;
		Inc(FByteNumber);
		if FByteNumber = 3 then
		begin
			FByteNumber := 0;
			if (FComBytes[0] and 64) = 64 then
			begin
				PacketTime := Longint(GetTickCount) - FTimeOffset;
				if FMutex.WaitFor(1000) <> wrSignaled then Exit;
				DX := (FComBytes[0] and 3) shl 6 + FComBytes[1];
				DY := (FComBytes[0] and 12) shl 4 + FComBytes[2];
				if DX >= 128 then DX := DX - 256;
				if DY >= 128 then DY := DY - 256;
				{$ifdef Messprotokoll}
				if not FFirstMeasure then FStringList.Add('Mauspaket von ' + IntToStr(PacketTime - PACKET_DURATION) + 'ms bis ' + IntToStr(PacketTime) + 'ms: (' + IntToStr(DX) + '; ' + IntToStr(DY) + ')');
				{$endif}
				Inc(FPacketNumber);
				FSumX := FSumX + DX;
				FSumY := FSumy + DY;
				// klappt ohne folgende Zeilen besser
(*				if FPacketNumber <= FPacketMaximum then
				begin
					FSumX := FSumX + DX;
					FSumY := FSumy + DY;
					if FPacketNumber = FPacketMaximum then
					begin
						FLastMeasureTime := FLastMeasureTime + Interval;
						ValuesIn;
					end;
				end
				else*)
(*				begin
					if (PacketTime < FLastMeasureTime + Interval) or (FPacketNumber <= FPacketMaximum) then //Inc(FPacketNumber)
					begin
						FSumX := FSumX + DX;
						FSumY := FSumy + DY;
					end
					else
					begin
						FLastMeasureTime := FLastMeasureTime + Interval;
						FSumX := Round(FSumX / FPacketNumber * FPacketMaximum);
						FSumY := Round(FSumY / FPacketNumber * FPacketMaximum);
						ValuesIn;

						FSumX := DX;
						FSumY := DY;
						FPacketNumber := 1;
					end;
				end;*)
				FMutex.SetEvent;
			end
		end;
	end;
end;

procedure TMouseMeasure.DoTimer(Sender: TObject);
begin
	if not Initialized or (Interval = NO_INTERVAL) then Exit;
	if FMutex.WaitFor(1000) <> wrSignaled then Exit;
	FTimer.Enabled := True;
	// klappt ohne folgende Zeile besser
	//  if Longint(GetTickCount) - FTimeOffset >= FLastMeasureTime + Interval then
	begin
		FLastMeasureTime := FLastMeasureTime + Interval;
		if FPacketNumber = 0 then
		begin
			FSumX := 0;
			FSumY := 0;
		end
		else
		begin
			if Abs(FSumX) >= 2 * FNormalPacketNumber then FSumX := Round(FSumX * FNormalPacketNumber / FPacketNumber);
			if Abs(FSumY) >= 2 * FNormalPacketNumber then	FSumY := Round(FSumY * FNormalPacketNumber / FPacketNumber);
		end;
		{$ifdef Messprotokoll}
		if not FFirstMeasure then FStringList.Add('Timeout bei ' + IntToStr(Longint(GetTickCount) - FTimeOffset) + 'ms; ' + IntToStr(FPacketNumber) + ' Pakete verwendet -> (' + IntToStr(FSumX) + '; ' + IntToStr(FSumY) + ')');
		{$endif}
		FPacketNumber := 0;
		ValuesIn;
		FSumX := 0;
		FSumY := 0;
	end;
	FMutex.SetEvent;
end;

function TMouseMeasure.GetValues(var X: Integer; var Y: Integer): Boolean;
var Counter: Integer;
		FNewMeasureTime: Longint;
begin
	if Interval = NO_INTERVAL then
	begin
		if FMutex.WaitFor(1000) <> wrSignaled then Exit;
		FNewMeasureTime := GetTickCount - FTimeOffset;
		if FPacketNumber = 0 then
		begin
			FSumX := 0;
			FSumY := 0;
		end
		else
		begin
			FNormalPacketNumber := (FNewMeasureTime - FLastMeasureTime) / PACKET_DURATION;
			if (Abs(FSumX) >= 2 * FNormalPacketNumber) then FSumX := Round(FSumX * FNormalPacketNumber / FPacketNumber);
			if (Abs(FSumY) >= 2 * FNormalPacketNumber) then FSumY := Round(FSumY * FNormalPacketNumber / FPacketNumber);
		end;
		FLastMeasureTime := FNewMeasureTime;
		FPacketNumber := 0;
		X := FSumX;
		Y := FSumY;
		FSumX := 0;
		FSumY := 0;
		FMutex.SetEvent;
		GetValues := True;
	end
	else
	begin
		try
			while Initialized and (FFifo.Count = 0) do Application.ProcessMessages;
			if not Initialized or (FFifo.Count = 0) then
			begin
				X := 0;
				Y := 0;
				GetValues := False;
			end
			else
			begin
				if FFirstMeasure then
				begin
					FLastMeasureTime := 0;
					FTimeOffset := GetTickCount;
					FFirstMeasure := False;
					for Counter := 0 to FFifo.Count - 2 do
					begin
						Dispose(FFifo.Items[0]);
						FFifo.Delete(0);
					end;
				end;
				ValuesOut(X, Y);
				GetValues := True;
			end;
		except on Exception do
			begin
				X := 0;
				Y := 0;
				GetValues := False;
				FMutex.SetEvent;
			end;
		end;
	end;
end;

procedure TMouseMeasure.ValuesOut(var X: Integer; var Y: Integer);
var Values: PPoint;
begin
	Values := FFifo.Items[0];
	X := Values^.x;
	Y := Values^.y;
	Dispose(Values);
	FFifo.Delete(0);
end;

procedure TMouseMeasure.ValuesIn;
var Values: PPoint;
begin
	{$ifdef Messprotokoll}
	if not FFirstMeasure then FStringList.Add('-> Neuer Messwert bei ' + IntToStr(Longint(GetTickCount) - FTimeOffset) + 'ms für ' + IntToStr(FLastMeasureTime) + 'ms: (' + IntToStr(FSumX) + '; ' + IntToStr(FSumY) + ') <-');
	{$endif}
	Values := new(PPoint);
	Values^.x := FSumX;
	Values^.y := FSumY;
	FFifo.Add(Values);
end;

procedure TMouseMeasure.Reset;
begin
	if FTimer.Interval <> Interval then FTimer.Interval := Interval;
	FMutex.SetEvent;
	FFirstMeasure := True;
	FLastMeasureTime := 0;
	FPacketNumber := 0;
	FSumX := 0;
	FSumY := 0;
	FTimeOffset := GetTickCount;
	FNormalPacketNumber := Interval / PACKET_DURATION;
	if Interval <> NO_INTERVAL then FTimer.Enabled := True;
end;

procedure TMouseMeasure.SetInterval(const Value: Longint);
begin
	FInterval := Math.Max(Value, PACKET_DURATION);
	Reset;
end;

procedure Register;
begin
	RegisterComponents('PAKMA', [TMouseMeasure]);
end;

end.
