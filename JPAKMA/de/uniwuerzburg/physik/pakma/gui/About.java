//
//  About.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Tue Nov 11 2003.
//  Copyright (c) 2003 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import javax.swing.border.*;
import java.net.*;
import java.io.*;

import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;

public class About extends JWindow {
    private final static String LOGO = "images/jpakma-logo.png";
    private static ImageIcon logo = null;

    public About() {
        this( 0 );
    }

    public About( int timeout ) {
        addWindowListener( new WindowAdapter() {
            public void windowDeactivated( WindowEvent e ) {
                toFront();
            }
        } );
            
        addMouseListener( new MouseAdapter() {
            public void mouseClicked( MouseEvent e ) {
                setVisible( false );
            }
        } );

        Container c = getContentPane();
        c.setBackground( Color.white );
        Border b = BorderFactory.createCompoundBorder(
                        BorderFactory.createLineBorder( Color.black, 2 ),
                        BorderFactory.createEmptyBorder( 20, 20, 20, 20 ) );
        JPanel p = new JPanel( new TableLayout( "f" ) );
        p.setBackground( Color.white );
        p.setBorder( b );
        c.add( p, BorderLayout.CENTER );
        
        p.add( new JLabel( getLogo() ) );
        JLabel text = new JLabel();
        text.setBorder( BorderFactory.createEmptyBorder( 15, 0, 0, 0 ) );
        text.setHorizontalAlignment( JLabel.CENTER );
        text.setHorizontalTextPosition( JLabel.CENTER );
        p.add( text );
        text.setText( getDescription() );

        pack();
        WindowUtilities.centerWindow( this );
        setVisible( true );
        toFront();

        if ( timeout>0 ) {
            Thread timer = new CloseTimer( timeout );
            timer.start();
        }
    }

    protected String getDescription() {
        StringWriter sw = new StringWriter();
        sw.write( "<html><div align=center>" );
        sw.write( "<p><b><font size=+2>JPAKMA</font></b>" );
        sw.write( "<p><b>"+LT( "Revision" )+" "+Application.getVersion()+"</b>" );
        sw.write( "<p><hr>" );
        sw.write( "<p>"+LT( "University of Wuerzburg" ) );
        sw.write( "<p>"+LT( "Germany" ) );
        sw.write( "<p>"+LT( "Department of Physics" ) );
        sw.write( "<p>"+LT( "Physics Didactics" ) );
        sw.write( "<p><hr>" );
        sw.write( "<p>"+LT( "Developers:" ) );
        sw.write( "<p><i>Oliver G&ouml;&szlig;wein</i>" );
        sw.write( "<p><i>Stefan Sch&ouml;nberger</i>" );
        sw.write( "<p><i>Michael Suleder</i>" );
        sw.write( "</div></html>" );
        return sw.toString();
    }

    public static ImageIcon getLogo() {
        if ( logo!=null )
            return logo;
        else {
            Image img = null;       
            URL url = Application.getResource( LOGO );
            if ( url!=null )
                img = Toolkit.getDefaultToolkit().getImage( url );
            return img==null?null:new ImageIcon( img );
        }
    }
    
    protected String LT( String s ) {
        return LocalizedStrings.get( s );
    }
    
    private class CloseTimer extends Thread {
        private int timeout = 10000;
        
        public CloseTimer( int timeout ) {
            this.timeout = timeout;
        }
        
        public void run() {
            try {
                sleep( timeout );
            } catch ( Exception e ) {
            }
            setVisible( false );
            dispose();
        }
    }
}
