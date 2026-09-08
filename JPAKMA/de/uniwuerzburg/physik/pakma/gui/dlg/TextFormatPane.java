//
//  TextFormatPane.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Tue Nov 18 2003.
//  Copyright (c) 2003 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;
import de.uniwuerzburg.physik.pakma.gui.widget.TextAreaWidget;
import de.uniwuerzburg.physik.pakma.gui.util.*;

public class TextFormatPane extends PropertySubPanel {
    protected JLabel lStock = new JLabel( LocalizedStrings.get( "Format" )+":  " );
    protected JLabel lCustom = new JLabel( LocalizedStrings.get( "Pattern" )+":  " );
    protected JComboBox cbStock = null;
    protected String[] formats = null;
    protected JTextField tCustom = new JTextField( 16 );
    protected String attr = TextAreaWidget.ATTR_NUMBER_FORMAT;
    
    public TextFormatPane( String attr ) {
        this( attr, null );
    }
    
    public TextFormatPane( String attr, String title ) {
        super( title );
        
        if ( attr!=null )
            this.attr = attr;
        
        setLayout( new TableLayout( "f", 15 ) );
        
        formats = new String[]{ LocalizedStrings.get( "default" ),
            LocalizedStrings.get( "custom" ),
            "0.##", "0.###E0", "##0.#####E0", "00%", "0.00 s", "0.00 m/s" };
        cbStock = new JComboBox( formats );
        cbStock.addActionListener( new StockAction() );
        
        JPanel p = new JPanel( new LineLayout() );
        p.add( lStock, LineLayout.FIXED );
        p.add( cbStock, LineLayout.FILL );
        add( p );
        
        p = new JPanel( new LineLayout() );
        p.add( lCustom, LineLayout.FIXED );
        p.add( tCustom, LineLayout.FILL );
        add( p );
    }

    public JComponent getStandardInputTarget() {
        return cbStock;
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        String format = wm.getString( attr, null );
        if ( format==null || format.trim().length()==0 ) {
            cbStock.setSelectedIndex( 0 );
        } else {
            int i;
            for ( i=2; i<formats.length; i++ ) {
                if ( formats[i].equals( format ) ) {
                    cbStock.setSelectedIndex( i );
                    break;
                }
            }
            if ( i>=formats.length ) {
                cbStock.setSelectedIndex( 1 );
                tCustom.setText( format );
            }
        }
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        String format = tCustom.getText();
        if ( cbStock.getSelectedIndex()==0 || format.trim().length()==0 )
            wm.remove( attr );
        else 
            wm.setString( attr, tCustom.getText() );
    }

    private class StockAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            JComboBox cb = (JComboBox)e.getSource();
            int idx = cb.getSelectedIndex();
            if ( idx==0 ) {
                tCustom.setText( "" );
            } else if ( idx>1 )
                tCustom.setText( (String)cb.getSelectedItem() );
            tCustom.setEnabled( idx==1 );
        }
    }
}
