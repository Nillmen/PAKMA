object ProjektBemerkungenForm: TProjektBemerkungenForm
  Left = 413
  Top = 247
  BorderIcons = [biSystemMenu]
  BorderStyle = bsDialog
  Caption = 'Project comments'
  ClientHeight = 253
  ClientWidth = 220
  Color = clBtnFace
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -11
  Font.Name = 'MS Sans Serif'
  Font.Style = []
  OldCreateOrder = False
  OnShow = FormShow
  PixelsPerInch = 96
  TextHeight = 13
  object Label5: TLabel
    Left = 8
    Top = 8
    Width = 84
    Height = 13
    Caption = 'Project comments'
  end
  object mBemerkungen: TMemo
    Left = 8
    Top = 28
    Width = 204
    Height = 182
    ScrollBars = ssBoth
    TabOrder = 0
  end
  object babbruch: TBitBtn
    Left = 118
    Top = 220
    Width = 75
    Height = 25
    Cancel = True
    Caption = 'Cancel'
    ModalResult = 2
    TabOrder = 1
    NumGlyphs = 2
  end
  object bok: TBitBtn
    Left = 28
    Top = 220
    Width = 75
    Height = 25
    HelpContext = 2
    Caption = 'OK'
    Default = True
    ModalResult = 1
    TabOrder = 2
    OnClick = bokClick
    NumGlyphs = 2
  end
end
