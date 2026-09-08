//
//  ColorPane.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Oct 30 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import javax.swing.border.TitledBorder;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;

public class ColorPane extends JPanel {
    protected Color defColor = null;
    protected JTextField r = null;
    protected JTextField g = null;
    protected JTextField b = null;
    protected JTextField a = null;
    protected JLabel l = new JLabel( " " );
    protected ColorFieldListener cfl = new ColorFieldListener();

    public ColorPane( String text,
                      JTextField r, JTextField g, JTextField b, JTextField a,
                      Color defColor ) {
        this.defColor = defColor;
        this.r = r;
        this.g = g;
        this.b = b;
        this.a = a;

        setBorder( new TitledBorder( LocalizedStrings.get( text ) ) );
        setLayout( new TableLayout( "f", 5 ) );
        l.setBorder( BorderFactory.createMatteBorder( 2, 5, 2, 5,
                                                      Color.black ) );
        l.setOpaque( true );
        l.setBackground( defColor );
        l.setHorizontalAlignment( SwingConstants.CENTER );
        add( l );
        JPanel sub = new JPanel( new TableLayout( "rf", 5 ) );
        sub.add( new JLabel( "R: " ) );
        r.addActionListener( cfl );
        r.addFocusListener( cfl );
        sub.add( r );
        sub.add( new JLabel( "G: " ) );
        g.addActionListener( cfl );
        g.addFocusListener( cfl );
        sub.add( g );
        sub.add( new JLabel( "B: " ) );
        b.addActionListener( cfl );
        b.addFocusListener( cfl );
        sub.add( b );
        if ( a!=null ) {
            sub.add( new JLabel( "Alpha: " ) );
            sub.add( a );
        }
        add( sub );
        JButton bPicker = new JButton( LocalizedStrings.get( "Color picker" ) );
        bPicker.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                Color c = getDefColor();
                c = JColorChooser.showDialog( null,
                                              LocalizedStrings.get( "Choose color" ), c );
                setColor( c );
            }} );
        add( bPicker );

        updateColorDisplay();
    }

    protected void finalize() throws Throwable {
        super.finalize();
        r.removeActionListener( cfl );
        g.removeActionListener( cfl );
        b.removeActionListener( cfl );
        r.removeFocusListener( cfl );
        g.removeFocusListener( cfl );
        b.removeFocusListener( cfl );
    }

    protected void updateColorDisplay() {
        int cr = 0, cg = 0, cb = 0;
        boolean script = false;
        try {
            cr = Integer.parseInt( r.getText() );
            cg = Integer.parseInt( g.getText() );
            cb = Integer.parseInt( b.getText() );
        } catch ( Exception er ) {
            script = true;
        }
        if ( script ) {
            l.setBackground( Color.gray );
            l.setText( "Script" );
        } else {
            l.setBackground( new Color( cr, cg, cb ) );
            l.setText( " " );
        }
    }

    public void update() {
        updateColorDisplay();
    }
    
    protected JTextField getR() { return r; }
    protected JTextField getG() { return g; }
    protected JTextField getB() { return b; }
    protected JTextField getA() { return a; }
    protected Color getDefColor() { return defColor; }

    public Color getColor() {
        int cr = 0, cg = 0, cb = 0, ca = 255;
        try {
            cr = Integer.parseInt( r.getText() );
            cg = Integer.parseInt( g.getText() );
            cb = Integer.parseInt( b.getText() );
            if ( a!=null )
                ca = Integer.parseInt( a.getText() );
        } catch ( Exception er ) {
        }
        return new Color( cr, cg, cb, ca );
    }
    
    public void setColor( Color c ) {
        try {
            r.setText( String.valueOf( c.getRed() ) );
            g.setText( String.valueOf( c.getGreen() ) );
            b.setText( String.valueOf( c.getBlue() ) );
            if ( a!=null )
                a.setText( String.valueOf( c.getAlpha() ) );
            updateColorDisplay();
        } catch( Exception ex ){
        }
    }

    class ColorFieldListener extends FocusAdapter implements ActionListener {
        public void focusLost( FocusEvent ev ) {
            updateColorDisplay();
        }

        public void actionPerformed( ActionEvent evt ) {
            updateColorDisplay();
        }
    }
}
