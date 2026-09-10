object was_zuerst_ladenform: Twas_zuerst_ladenform
  Left = 622
  Top = 124
  BorderIcons = []
  BorderStyle = bsDialog
  Caption = 'Project is opened'
  ClientHeight = 98
  ClientWidth = 181
  Color = clBtnFace
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -11
  Font.Name = 'MS Sans Serif'
  Font.Style = []
  OldCreateOrder = False
  OnCreate = FormCreate
  OnHide = FormHide
  OnShow = FormShow
  PixelsPerInch = 96
  TextHeight = 13
  object lprojekt: TLabel
    Left = 8
    Top = 8
    Width = 36
    Height = 13
    Caption = 'Projekt:'
  end
  object bpakma_zuerst_laden: TSpeedButton
    Left = 8
    Top = 45
    Width = 164
    Height = 22
    Anchors = [akTop]
    Caption = 'Load &PAKMA first'
    Flat = True
    Layout = blGlyphRight
    Margin = 8
    OnClick = bpakma_zuerst_ladenClick
  end
  object bvisedit_zuerst_laden: TSpeedButton
    Left = 8
    Top = 67
    Width = 164
    Height = 22
    Anchors = [akTop]
    Caption = 'Load &VisEdit first'
    Flat = True
    Layout = blGlyphRight
    Margin = 8
    Spacing = 8
    OnClick = bvisedit_zuerst_ladenClick
  end
  object Bevel: TBevel
    Left = 0
    Top = 32
    Width = 325
    Height = 2
    Anchors = [akLeft, akTop, akRight]
    Shape = bsTopLine
  end
end
