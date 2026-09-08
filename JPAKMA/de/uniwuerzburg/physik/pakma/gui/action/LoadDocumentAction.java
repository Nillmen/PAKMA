package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.*;
import java.awt.event.*;
import java.io.*;
import java.net.*;
import javax.swing.*;
import java.util.zip.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class LoadDocumentAction extends FileAction {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            if ( CPTools.hasChanged( v ) ) {
                int o = JOptionPane.showConfirmDialog( null,
                            LT( "The current document has changed, "
                                +"do you want to discard these changes?" ),
                            LT( "Document changed" ),
                            JOptionPane.YES_NO_OPTION,
                            JOptionPane.WARNING_MESSAGE );
                if ( o!=JOptionPane.YES_OPTION )
                    return;
            }
            File f = getInputFile( LT( "JPAKMA Projects (*.pap)|pap" ),
                                   new ProjectPreview() );
            if ( f!=null ) {
                v.execute( new LoadDocumentCommand( v.getDocument(), f ) );
                CPTools.clearUndoLists( v );
                Application.getApplication().setTitle( f.getName() );
            }
        }
    }

//      protected boolean hasChanged( View v ) {
//          return v.getDocument().isModified();
//      }
}

class ProjectPreview extends FileAction.FilePreview
    implements ActionListener {
    private Document doc = null;
    private WidgetPanel panel = null;
    private JCheckBox enable = null;
    private JPanel preview = null;
    private boolean enabled = true;

    public ProjectPreview() {
        doc = new Document();
        setPreferredSize( new Dimension( 192, 168 ) );
        setBorder( BorderFactory.createEmptyBorder( 0, 5, 0, 0 ) );
        setLayout( new BorderLayout() );
        enable = new JCheckBox( Application.LT( "Show preview" ), enabled );
        enable.addActionListener( this );
        add( enable, BorderLayout.SOUTH );
        preview = new JPanel( new BorderLayout() );
        preview.setBorder( BorderFactory.createEtchedBorder() );
        preview.setBackground( Color.white );
        add( preview, BorderLayout.CENTER );
        panel = new WidgetPanel( doc, "GR" );
        panel.setOpaque( false );
        panel.setDesignMode( true );
        preview.add( panel, BorderLayout.CENTER );
    }

    protected void loadProject( File f ) {
        if ( f==null ) {
            doc.clear();
            panel.setToolTipText( null );
            preview.setBackground( getBackground() );
            return;
        }

        panel.setToolTipText( f.getPath() );
        preview.setBackground( Color.white );

        try {
            URL url = f.toURL();
            String error = loadDocument( url, true );
            if ( error!=null )
                error = loadDocument( url, false );
            if ( error!=null ) {
                doc.clear();
                return;
            }
        } catch ( Exception e ) {
            return;
        }

        scalePreviewTo( preview );
    }

    private String loadDocument( URL source, boolean compressed ) {
        URL context = doc.getContext();
        try {
            String encoding = "";
            InputStream fs;
            if ( compressed )
                fs = new GZIPInputStream( source.openStream() );
            else
                fs = source.openStream();
            doc.setContext( source );
            if ( !doc.read( fs, encoding = "UTF-8" ) ) {
                fs = new GZIPInputStream( source.openStream() );
                doc.read( fs, encoding = "ISO-8859-1" );
            }
        } catch ( Exception ex ) {
            doc.setContext( context );
            String msg = ex.getMessage();
            return msg!=null?msg:"unknown";
        }
        return null;
    }        
    
    protected void scalePreviewTo( JComponent comp ) {
        Insets i = comp.getInsets();
        panel.scaleTo( new Dimension( (comp.getWidth()-i.left-i.right-1),
                                      (comp.getHeight()-i.top-i.bottom-1) ) );
    }

    public void setBounds( int x, int y, int w, int h ) {
        super.setBounds( x, y, w, h );
        scalePreviewTo( preview );
    }

    public void actionPerformed( ActionEvent e ) {
        boolean state = enable.isSelected();
        if ( state==enabled )
            return;
        enabled = state;
        loadProject( enabled?getCurrentFile():null );
    }

    public void previewFile( File file ) {
        if ( enabled )
            loadProject( file );
    }
}
