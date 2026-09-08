//
//  DashedLinePane.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Nov 06 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import java.awt.image.*;
import java.awt.geom.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;
import de.uniwuerzburg.physik.pakma.gui.widget.VectorWidget;
import de.uniwuerzburg.physik.pakma.gui.util.*;

public class DashedLinePane extends PropertySubPanel {
    protected JLabel lStock = new JLabel( LocalizedStrings.get( "Dashes" )+":  " );
    protected JLabel lCustom = new JLabel( LocalizedStrings.get( "Pattern" )+":  " );
    protected JComboBox cbStock = null;
    protected String[] dashes = null;
    protected JTextField tCustom = new JTextField( 16 );
    protected String attr = VectorWidget.ATTR_LINE_DASHES;

    public DashedLinePane() {
        this( null, null );
    }
    
    public DashedLinePane( String attr ) {
        this( attr, null );
    }
    
    public DashedLinePane( String attr, String title ) {
        super( title );

        if ( attr!=null )
            this.attr = attr;

        setLayout( new TableLayout( "f", 15 ) );

        dashes = new String[]{ LocalizedStrings.get( "none" ),
                               LocalizedStrings.get( "custom" ),
                               "- ", ". ", "- . ", "-- ", "- . ", "-- . " };
        cbStock = new JComboBox( dashes );
        cbStock.setRenderer( new DashRenderer() );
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
        String dash = wm.getString( attr, null );
        if ( dash==null || dash.trim().length()==0 ) {
            cbStock.setSelectedIndex( 0 );
        } else {
            int i;
            for ( i=2; i<dashes.length; i++ ) {
                if ( dashes[i].equals( dash ) ) {
                    cbStock.setSelectedIndex( i );
                    break;
                }
            }
            if ( i>=dashes.length ) {
                cbStock.setSelectedIndex( 1 );
                tCustom.setText( dash );
            }
        }
    }
    
    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        String dash = tCustom.getText();
        if ( cbStock.getSelectedIndex()==0 || dash.trim().length()==0 )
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

class DashRenderer extends JLabel implements ListCellRenderer {
    private final static int IMG_WIDTH = 96;
    private final static int IMG_HEIGHT = 16;
    private int iw = -1;
    private int ih = -1;
    private BufferedImage img = null;
    private ImageIcon icon = new ImageIcon();
    
    public DashRenderer() {
        setOpaque( true );
        setHorizontalAlignment( CENTER );
        setVerticalAlignment( CENTER );
    }
    
    private ImageIcon paintDash( String dash, Color foregnd, Color backgnd,
                                 int w, int h ) {
        Stroke stroke = new DashStroke( dash, 4.0f );
        GeneralPath path = new GeneralPath();
        path.moveTo( IMG_WIDTH*0.1f, IMG_HEIGHT*0.5f );
        path.lineTo( IMG_WIDTH*0.9f, IMG_HEIGHT*0.5f );
        Shape shape = stroke.createStrokedShape( path );
        
        if ( img==null || w!=iw || h!=ih ) {
            img = new BufferedImage( w, h, BufferedImage.TYPE_INT_RGB );
            iw = w; ih = h;
            icon.setImage( img );
        }
        Graphics2D g = (Graphics2D)img.getGraphics();
        g.setColor( backgnd );
        g.fillRect( 0, 0, iw, ih );
        g.setStroke( stroke );
        g.setColor( foregnd );
        g.fill( shape );
        
        return icon;
    }
    
    /*
     * This method finds the image and text corresponding
     * to the selected value and returns the label, set up
     * to display the text and image.
     */
    public Component getListCellRendererComponent( JList list,
                                                   Object value,
                                                   int index,
                                                   boolean isSelected,
                                                   boolean cellHasFocus ) {
        if ( value==null ) {
            setText( "" );
            setIcon( null );
            return this;
        }
        
        String dash = value.toString();
        Color fgnd, bgnd;
        
        if ( isSelected ) {
            bgnd = list.getSelectionBackground();
            fgnd = list.getSelectionForeground();
        } else {
            bgnd = list.getBackground();
            fgnd = list.getForeground();
        }
        setBackground( bgnd );
        setForeground( fgnd );
        
        char ch = dash.charAt( 0 );
        if ( ch!='.' && ch!='-' && ch!=' ' ) {
            setText( dash );
            setIcon( null );
        } else {
            setText( null );
            int width = IMG_WIDTH;
            setIcon( paintDash( dash, fgnd, bgnd, width, IMG_HEIGHT ) );
        }
        
        return this;
    }
}
