package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.*;
import java.awt.event.*;
import java.io.*;
import java.net.URL;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;
import de.uniwuerzburg.physik.pakma.gui.util.ImagePreview;


public class ChangeImageAction extends FileAction {
    public URL chooseImage() {
        File f = getInputFile( LT( "Image files|jpg,jpeg,gif,png" ),
                               new ImagePreviewProxy() );
        if ( f!=null ) {
            try {
                return f.toURL();
            } catch( Exception ex ) {
            }
        }
        return null;
    }
    
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            WidgetModel m = w.getModel();
            View v = w.getView();
            URL img = chooseImage();
            if ( img!=null ) {
                try {
                    v.execute( new ImageWidgetCommand( m, img ) );
                } catch( Exception ex ) {
                }
            }
        }
    }

    class ImagePreviewProxy extends FileAction.FilePreview {
        private ImagePreview ip;

        public ImagePreviewProxy() {
            setBorder( BorderFactory.createTitledBorder( LT( "Preview" ) ) );
            setLayout( new BorderLayout() );
            ip = new ImagePreview( ImagePreview.DONT_SCALE_UP );
            add( ip, BorderLayout.CENTER );
        }

        public Dimension getPreferredSize() {
            return new Dimension( 100, 100 );
        }

        public void previewFile( File f ) {
            if ( f==null )
                ip.preview( (URL)null );
            else {
                try {
                    ip.preview( f.toURL() );
                } catch ( Exception e ) {
                }
            }
        }
    }    
}
