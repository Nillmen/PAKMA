package de.uniwuerzburg.physik.pakma.gui;


import java.awt.BorderLayout;
import java.awt.Container;
import java.awt.Dimension;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.io.File;
import java.io.IOException;
import java.net.MalformedURLException;
import java.net.URL;
import java.util.EmptyStackException;
import java.util.Stack;
import javax.swing.AbstractButton;
import javax.swing.JEditorPane;
import javax.swing.JFrame;
import javax.swing.JScrollPane;
import javax.swing.JToolBar;
import javax.swing.event.HyperlinkEvent;
import javax.swing.event.HyperlinkListener;
import javax.swing.text.html.HTMLDocument;
import javax.swing.text.html.HTMLFrameHyperlinkEvent;

import de.uniwuerzburg.physik.pakma.util.*;


public class HelpViewer extends JFrame implements HyperlinkListener {
    protected JEditorPane text;
    protected JToolBar toolbar;
    protected URLHistory history;
    protected AbstractButton bwd, fwd;
    protected LocalizedStrings localizer;

    public HelpViewer() {
        super( Application.LT( "Help" )+" - JPAKMA v"+Application.getVersion() );

        localizer = new LocalizedStrings();

        AbstractButton b;
        Container content = getContentPane();
        content.setLayout( new BorderLayout() );
        try {
            text = new JEditorPane( getDocumentBase() );
        } catch ( IOException e ) {
            text = new JEditorPane();
            EventLog.out.put( EventLog.ERROR, this, 
                              "Help index not found" );
        }
        text.setEditable( false );
        text.addHyperlinkListener( this ); 

        history = new URLHistory( text.getPage() );

        JScrollPane sp = new JScrollPane( text );
        sp.setPreferredSize( new Dimension( 400, 300 ) );
        content.add( sp, BorderLayout.CENTER );

        content.add( toolbar = new JToolBar(), BorderLayout.NORTH );
        toolbar.add( b = new ToolBarPushButton( "images/index.gif") );
        b.addActionListener( new IndexAction() );
        toolbar.add( bwd = new ToolBarPushButton( "images/backward.gif" ) );
        bwd.addActionListener( new BackwardAction() );
        bwd.setEnabled( false );
        toolbar.add( fwd = new ToolBarPushButton( "images/forward.gif" ) );
        fwd.addActionListener( new ForwardAction() );
        fwd.setEnabled( false );
        toolbar.add( b = new ToolBarPushButton( "images/print.gif" ) );
        b.addActionListener( new PrintAction() );

        WindowUtilities.centerWindow( this );
        show();
    }

    protected URL getDocumentBase() {
        final String basedir = "help";
        final String index = "index.html";
        URL url = getResource( basedir
                               +"/"+localizer.getLanguage()
                               +"/"+index );
        if ( url==null ) {
            EventLog.out.put( EventLog.WARN, this,
                              "No language specific help pages for '"
                              +localizer.getLanguage()+"'" );
            url = getResource( basedir+"/"+index );
        }
        return url;
    }

    protected URL getResource( String filename ) {
        URL url = null;
        try {
            File f = new File( filename );
            if ( f.exists() && f.canRead() ) {
                try {
                    url = new URL( "file", "", filename );
                } catch ( MalformedURLException e ) {
                    url = null;
                }
            }
        } catch ( Exception e2 ) {
            url = null;
        }
        if ( url==null ) {
            url = Application.getResource( filename );
        }
        return url;
    }

    public void hyperlinkUpdate( HyperlinkEvent e ) {
        if ( e.getEventType()==HyperlinkEvent.EventType.ACTIVATED ) {
            JEditorPane pane = (JEditorPane)e.getSource();
            if ( e instanceof HTMLFrameHyperlinkEvent ) {
                HTMLFrameHyperlinkEvent  evt = (HTMLFrameHyperlinkEvent)e;
                HTMLDocument doc = (HTMLDocument)pane.getDocument();
                doc.processHTMLFrameHyperlinkEvent( evt );
            } else {
                setPage( e.getURL() );
            }
        }
    }

    protected void setPage( URL url ) {
        try {
            text.setPage( url );
            history.followURL( url );
            bwd.setEnabled( history.canGoBackward() );
            fwd.setEnabled( history.canGoForward() );
        } catch( IOException ioe ) {
            EventLog.out.put( EventLog.WARN, this, 
                              "Help page not found: "+url.toString() );
        }
    }

    public void clearHistory() {
        history.clear();
    }

    public void goForward() {
        if ( history.canGoForward() )
            setPage( history.goForward() );
    }

    public void goBackward() {
        if ( history.canGoBackward() )
            setPage( history.goBackward() );
    }

    protected class PrintAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            PrintUtilities.printComponent( text );
        }
    }

    protected class BackwardAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            goBackward();
        }
    }

    protected class ForwardAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            goForward();
        }
    }

    protected class IndexAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            clearHistory();
            setPage( getDocumentBase() );
        }
    }

    protected class URLHistory {
        private URL root;
        private Stack backward, forward;

        public URLHistory( URL root ) {
            this.root = root;
            clear();
        }

        public URL goBackward() {
            if ( canGoBackward() )
                forward.push( backward.pop() );
            return getCurrentURL();
        }

        public URL goForward() {
            if ( canGoForward() )
                backward.push( forward.pop() );
            return getCurrentURL();
        }

        public void followURL( URL url ) {
            if ( forward.size()>0 && forward.peek().equals( url ) ) {
                // gleicher Pfad wie in der History wird verfolgt
                goForward();
            } else if ( backward.size()==0 
                        || !backward.peek().equals( url ) ) {
                // ein neuer Pfad wurde eingeschlagen
                forward.clear();
                backward.push( url );
            }
        }

        public URL getCurrentURL() {
            try {
                return (URL)backward.peek();
            } catch ( EmptyStackException e ) {
                return root;
            }            
        }

        public boolean canGoForward() {
            return forward.size()>0;
        }

        public boolean canGoBackward() {
            return backward.size()>1;
        }

        public void clear() {
            backward = new Stack();
            forward = new Stack();
            backward.push( root );
        }
    }
}
