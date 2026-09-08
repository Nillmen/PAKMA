//
//  TextAreaSheet.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Mon Nov 17 2003.
//  Copyright (c) 2003 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class TextAreaSheet extends PropertyDialogSheetIA
{
    private JCheckBox cbScript = new JCheckBox( LT( "Script mode" ) );
    private JCheckBox cbHTMLMode = new JCheckBox( LT( "HTML mode" ) );
    private JLabel lbText = new JLabel( LT( "Text: " ) );
    private JTextField tfText = new JTextField( 15 );
    private JComboBox cbAlign = null;
    private TextFormatPane pFormat;
    private FontPane pFont;
    
    public TextAreaSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );
        
        JPanel sub = createSubPanel( "Content", new TableLayout( "f", 10 ) );
        JPanel p = new JPanel( new TableLayout( "lf", 10 ) );
        p.add( lbText );
        p.add( tfText );
        sub.add( p );
        p = new JPanel( new LineLayout() );
        p.add( cbScript );
        p.add( cbHTMLMode );
        sub.add( p );

        p = new JPanel( new TableLayout( "lf", 10 ) );
        cbAlign = new JComboBox( new String[]{ LT( "left" ),
            LT( "center" ), LT( "right" ) } );
        p.add( new JLabel( LT( "Alignment" )+": " ) );
        p.add( cbAlign );
        sub.add( p );
        add( sub );
        
        add( pFormat = new TextFormatPane( TextAreaWidget.ATTR_NUMBER_FORMAT,
                                           LT( "Number format" ) ) );
        add( pFont = new FontPane( LT( "Font" ) ) );
    }
    
    public JComponent getStandardInputTarget() {
        return tfText;
    }
    
    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        
        cbHTMLMode.setSelected( wm.getBoolean( TextAreaWidget.ATTR_HTML ) );
        
        String script = wm.getString( TextAreaWidget.ATTR_TEXT_SCRIPT, null );
        if ( script!=null )
            tfText.setText( script );
        else
            tfText.setText( wm.getString( TextAreaWidget.ATTR_TEXT ) );
        cbScript.setSelected( script!=null );
        
        int align = wm.getInt( TextAreaWidget.ATTR_ALIGN );
        if ( align<0 && align>2 )
            align = 0;
        cbAlign.setSelectedIndex( align );
        
        pFormat.loadProperties( model );
        pFont.loadProperties( model );
    }
    
    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );
        
        wm.beginTransaction();
        try {
            if ( cbScript.isSelected() ) {
                wm.setString( TextAreaWidget.ATTR_TEXT_SCRIPT, tfText.getText() );	
            } else {
                wm.remove( TextAreaWidget.ATTR_TEXT_SCRIPT );
                wm.setString( TextAreaWidget.ATTR_TEXT, tfText.getText() );
            }
            wm.setInt( TextAreaWidget.ATTR_ALIGN, cbAlign.getSelectedIndex() );
            wm.setBoolean( TextAreaWidget.ATTR_HTML, cbHTMLMode.isSelected() );
            pFormat.saveProperties( model );
            pFont.saveProperties( model );
        } finally {
            wm.endTransaction();
        }
    }
}


