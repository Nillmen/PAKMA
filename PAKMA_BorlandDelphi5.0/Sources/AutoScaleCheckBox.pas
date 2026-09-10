unit AutoScaleCheckBox;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
	StdCtrls;

type
	TAutoScaleMode = (cbNormal, cbZero, cbPlusMinus);

	TAutoScaleCheckBox = class(TCustomControl)
	private
		fLocked, fAutoScale: Boolean;
		fMode: TAutoScaleMode;

		fOnChanged: TNotifyEvent;
		{ Private-Deklarationen }
	protected
		procedure SetLocked(Locked: Boolean);
		procedure SetAutoScale(AutoScale: Boolean);
		procedure SetMode(Mode: TAutoScaleMode);

		procedure Paint; override;
		procedure MouseDown(Button: TMouseButton; Shift: TShiftState; X, Y: Integer); override;
		{ Protected-Deklarationen }
	public
		constructor Create(AOwner: TComponent); override;
		{ Public-Deklarationen }
	published
		property Locked: Boolean read fLocked write SetLocked;
		property AutoScale: Boolean read fAutoScale write SetAutoScale;
		property Mode: TAutoScaleMode read fMode write SetMode;
		property OnChanged: TNotifyEvent read fOnChanged write fOnChanged;
		{ Published-Deklarationen }
	end;

procedure Register;

implementation

constructor TAutoScaleCheckBox.Create(AOwner: TComponent);
begin
	inherited;
	Width := 26;
	Height := 13;

	AutoScale := False;
	Mode := cbNormal;
end;

procedure TAutoScaleCheckBox.Paint;
begin
	Canvas.Pen.Color := clBtnShadow;
	Canvas.MoveTo(0, 11);
	Canvas.LineTo(0, 0);
	Canvas.LineTo(12, 0);
	Canvas.Pen.Color := cl3DDkShadow;
	Canvas.MoveTo(1, 10);
	Canvas.LineTo(1, 1);
	Canvas.LineTo(11, 1);
	Canvas.Pen.Color := cl3DLight;
	Canvas.MoveTo(1, 11);
	Canvas.LineTo(11, 11);
	Canvas.LineTo(11, 0);
	Canvas.Pen.Color := clBtnHighlight;
	Canvas.MoveTo(0, 12);
	Canvas.LineTo(12, 12);
	Canvas.LineTo(12, -1);

	Canvas.Pen.Color := clBtnShadow;
	Canvas.MoveTo(13, 11);
	Canvas.LineTo(13, 0);
	Canvas.LineTo(25, 0);
	Canvas.Pen.Color := cl3DDkShadow;
	Canvas.MoveTo(14, 10);
	Canvas.LineTo(14, 1);
	Canvas.LineTo(24, 1);
	Canvas.Pen.Color := cl3DLight;
	Canvas.MoveTo(24, 11);
	Canvas.LineTo(24, 11);
	Canvas.LineTo(24, 0);
	Canvas.Pen.Color := clBtnHighlight;
	Canvas.MoveTo(13, 12);
	Canvas.LineTo(25, 12);
	Canvas.LineTo(25, -1);

	if Locked then
	begin
		Canvas.Pen.Color := clRed;
		Canvas.Brush.Color := clRed;
	end
	else
	begin
		Canvas.Pen.Color := clWindow;
		Canvas.Brush.Color := clWindow;
	end;
	Canvas.Rectangle(2, 2, 11, 11);
	Canvas.Rectangle(15, 2, 24, 11);

	Canvas.Pen.Color := clBlack;
	Canvas.Pen.Width := 1;
	if AutoScale then
	begin
		Canvas.MoveTo(3, 3);
		Canvas.LineTo(10, 10);
		Canvas.MoveTo(3, 4);
		Canvas.LineTo(9, 10);
		Canvas.MoveTo(4, 3);
		Canvas.LineTo(10, 9);
		Canvas.MoveTo(3, 9);
		Canvas.LineTo(10, 2);
		Canvas.MoveTo(3, 8);
		Canvas.LineTo(9, 2);
		Canvas.MoveTo(4, 9);
		Canvas.LineTo(10, 3);
	end
	else
	begin
		Canvas.Pen.Color := clBtnShadow;
	end;
	case Mode of
		cbNormal:
		begin
			Canvas.MoveTo(17, 4);
			Canvas.LineTo(17, 10);
			Canvas.MoveTo(18, 5);
			Canvas.LineTo(19, 5);
			Canvas.MoveTo(19, 4);
			Canvas.LineTo(21, 4);
			Canvas.MoveTo(21, 5);
			Canvas.LineTo(21, 10);
		end;
		cbZero:
		begin
			Canvas.MoveTo(18, 3);
			Canvas.LineTo(21, 3);
			Canvas.MoveTo(21, 4);
			Canvas.LineTo(21, 9);
			Canvas.MoveTo(20, 9);
			Canvas.LineTo(17, 9);
			Canvas.MoveTo(17, 8);
			Canvas.LineTo(17, 3);
		end;
		cbPlusMinus:
		begin
			Canvas.MoveTo(19, 3);
			Canvas.LineTo(19, 8);
			Canvas.MoveTo(17, 5);
			Canvas.LineTo(22, 5);
			Canvas.MoveTo(17, 9);
			Canvas.LineTo(22, 9);
		end;
	end;
end;

procedure TAutoScaleCheckBox.SetLocked(Locked: Boolean);
begin
	fLocked := Locked;
	Repaint;
end;

procedure TAutoScaleCheckBox.SetAutoScale(AutoScale: Boolean);
begin
	fAutoScale := AutoScale;
	Repaint;
end;

procedure TAutoScaleCheckBox.SetMode(Mode: TAutoScaleMode);
begin
	fMode := Mode;
	Repaint;
end;

procedure TAutoScaleCheckBox.MouseDown(Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
var Action: Word;
begin
	inherited;
	if (Button = mbLeft) and not (ssDouble in Shift) then
	begin
		if X < 13 then
		begin
			if Locked and not AutoScale then Action := MessageDlg('Das Aktivieren der Autoskalierung für diese Variable könnte unerwünschte Folgen haben. Soll sie dennoch aktiviert werden?', mtConfirmation, [mbYes, mbNo], 0)
			else Action := mrYes;
			if Action = mrYes then AutoScale := not AutoScale;
		end
		else
			if AutoScale then Mode := TAutoScaleMode((Integer(Mode) + 1) mod 3);
	end;
	if (Button = mbRight) and not (ssDouble in Shift) then Locked := not Locked;
	if assigned(OnChanged) then OnChanged(Self);
end;

procedure Register;
begin
	RegisterComponents('PAKMA', [TAutoScaleCheckBox]);
end;

end.
