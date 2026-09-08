//
//  TextViewWidget.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Tue Mar 11 2003.
//  Copyright (c) 2003 __MyCompanyName__. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Point;
import java.io.IOException;
import java.net.URL;
import java.util.Observable;

import javax.swing.BorderFactory;
import javax.swing.JEditorPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.event.HyperlinkEvent;
import javax.swing.event.HyperlinkListener;
import javax.swing.text.html.HTMLDocument;
import javax.swing.text.html.HTMLFrameHyperlinkEvent;

import de.uniwuerzburg.physik.pakma.model.*;

public class TextViewWidget extends InteractiveWidgetBase {
    public final static String ATTR_URL = "url";
    public final static String ATTR_TEXT = "text";

    protected JEditorPane viewer = null;
    protected URL source = null;
    protected String text = null;
    protected int border = -1;
    protected JPanel panel = null;

    public TextViewWidget() {
        panel = new JPanel( new BorderLayout() );
        viewer = new JEditorPane();
        viewer.setEditable( false );
        viewer.addHyperlinkListener( new LinkController() );
        JScrollPane sp = new JScrollPane( viewer );
        panel.add( sp, BorderLayout.CENTER );
        add( panel );
        setInteractiveComponent( panel );
    }

    public TextViewWidget( WidgetModel model ) {
        super( model );
    }

    public void initializeModel( WidgetModel wm,
                                 Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setColor( WidgetModel.ATTR_COLOR, LIGHT_GRAY );
    }

    protected void setPage( URL url ) {
        //System.out.println( "setPage( "+url+" )" );
        try {
            viewer.setPage( url );
        } catch( IOException e ) {
            System.out.println( "Setting page source to "+url+" failed!" );
        }
        source = url;
    }

    protected void setText( String str ) {
        text = str;
        //System.out.println( "setText( "+str+" )" );
        viewer.setDocument( viewer.getEditorKit().createDefaultDocument() );
        if ( str!=null && str.startsWith( "<html>" ) ) {
            viewer.setContentType( "text/html" );
        }
        viewer.setText( str );
    }

    protected void update( Observable o ) {
        super.update( o );
        int b = model.getInt( "border", 1 );
        if ( b!=border ) {
            if ( b==0 )
                panel.setBorder( null );
            else {
                Color bc = Color.black;
                panel.setBorder( BorderFactory.createLineBorder( bc, b ) );
            }
            border = b;
        }
        Color c = model.getColor( WidgetModel.ATTR_COLOR, null );
        if ( c!=null ) {
            viewer.setBackground( c );
        }
        URL url = model.getURL( ATTR_URL, null );
        if ( url!=null ) {
            if ( source!=url )
                setPage( url );
        } else {
            String s = model.getString( ATTR_TEXT, "" );
            if ( s!=text )
                setText( s );
        }
    }

    protected class LinkController implements HyperlinkListener {
        public void hyperlinkUpdate( HyperlinkEvent e ) {
            if ( e.getEventType()==HyperlinkEvent.EventType.ACTIVATED ) {
                JEditorPane pane = (JEditorPane)e.getSource();
                if ( e instanceof HTMLFrameHyperlinkEvent ) {
                    HTMLFrameHyperlinkEvent  evt = (HTMLFrameHyperlinkEvent)e;
                    HTMLDocument doc = (HTMLDocument)pane.getDocument();
                    doc.processHTMLFrameHyperlinkEvent( evt );
                } else {
                    if ( model!=null )
                        model.setURL( ATTR_URL, e.getURL() );
                }
            }
        }
    }
}
