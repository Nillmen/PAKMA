//
//  FontPane.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Tue Nov 18 2003.
//  Copyright (c) 2003 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import javax.swing.event.*;
import javax.swing.border.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.TextAreaWidget;
import de.uniwuerzburg.physik.pakma.gui.util.*;

public class FontPane extends PropertySubPanel
{
    private JLabel fontExample;
    private JList fontList;
    private JComboBox fontSize;
    private JComboBox fontStyle;
    private String attrFont = TextAreaWidget.ATTR_FONT_FAMILY;
    private String attrSize = TextAreaWidget.ATTR_FONT_SIZE;
    private String attrStyle = TextAreaWidget.ATTR_FONT_STYLE;
    private String selFont = "sans serif";
    private int selStyle = Font.PLAIN;
    private int selSize = 12;
    private final static Font DEF_FONT = new Font( null, Font.PLAIN, 12 );
    private final static String EXAMPLE = "  ABCDEFGHabcdefgh 0123456789";

    public FontPane( String title ) {
        this( null, null, null, title );
    }

    public FontPane( String attrFont, String attrStyle, String attrSize, String title ) {
        super( title );
        
        if ( attrFont!=null )
            this.attrFont = attrFont;
        if ( attrStyle!=null )
            this.attrStyle = attrStyle;
        if ( attrSize!=null )
            this.attrSize = attrSize;
        
        setLayout( new TableLayout( "f", 15 ) );

        GraphicsEnvironment ge = GraphicsEnvironment.getLocalGraphicsEnvironment();
        String fonts[] = ge.getAvailableFontFamilyNames();

        add( new JScrollPane( fontList = new JList( fonts ) ) );            
        fontList.addListSelectionListener( new OnFontName() );
        fontList.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );

        JPanel p = new JPanel( new LineLayout() );
        p.add( new JLabel( LT( "Size" )+" " ), LineLayout.FIXED );
        
        fontSize = new JComboBox( new String[]{ "6", "8", "10", "12", "14", "16", 
                                                "18", "20", "24", "32", "48", "72" } );
        fontSize.setEditable( true );
        p.add( fontSize, new LineLayout.Constraint( 0.5 ) );
        p.add( new JLabel( LT( "Style" )+" " ), LineLayout.FIXED );
        
        fontStyle = new JComboBox( new String[]{ LT( "plain" ), LT( "bold" ),
                                                 LT( "italic" )  } );
        fontStyle.addItemListener( new OnFontStyle() );
        p.add( fontStyle, new LineLayout.Constraint( 1.0 ) );
        add( p );
        
        fontExample = new JLabel( " " );
        fontExample.setBorder( BorderFactory.createCompoundBorder(
                                  BorderFactory.createBevelBorder( BevelBorder.LOWERED ),
                                  BorderFactory.createEmptyBorder( 3, 3, 3, 3 ) ) );
        fontExample.setBackground( Color.white );
        add( fontExample );
    }

    public JComponent getStandardInputTarget() {
        return fontList;
    }

    protected void showFont( String name, int style ) {
        Font font;
        try {
            font = new Font( name, style, 12 );
        } catch ( Exception e ) {
            font = DEF_FONT;
        }
        fontExample.setFont( font );
        fontExample.setText( name+EXAMPLE );
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        String fontname = wm.getString( attrFont, selFont );
        selStyle = wm.getInt( attrStyle, Font.PLAIN );
        selSize = wm.getInt( attrSize, selSize );
        
        for( int i=0; i<fontList.getModel().getSize(); i++ ) {
            String f = fontList.getModel().getElementAt( i ).toString();
            if ( f.equals( fontname ) ) {
                fontList.setSelectedIndex( i );
                showFont( fontname, selStyle );
                selFont = fontname;
            }
        }
        
        String ss = String.valueOf( selSize );
        fontSize.setSelectedItem( ss );
        
        fontStyle.setSelectedIndex( selStyle );
    }
    
    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        wm.setString( attrFont, selFont );
        String s = fontSize.getSelectedItem().toString();
        try {
            wm.setInt( attrSize, Math.max( Integer.parseInt( s ), 2 ) );
        } catch ( Exception e ) {
        }
        wm.setInt( attrStyle, Math.max( 0, fontStyle.getSelectedIndex() ) );
    }
    
    private class OnFontName implements ListSelectionListener {
        public void valueChanged( ListSelectionEvent e ) {
            Object sel = fontList.getSelectedValue();
            if ( sel!=null ) {
                selFont = sel.toString();
                showFont( selFont, selStyle );
            }
        }
    }

    private class OnFontStyle implements ItemListener {
        public void itemStateChanged( ItemEvent e ) {
            int sel = fontStyle.getSelectedIndex();
            if ( sel>=0 && sel!=selStyle ) {
                selStyle = sel;
                showFont( selFont, selStyle );
            }
        }
    }
}
