package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Composite;
import java.awt.AlphaComposite;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Image;
import java.awt.image.ImageObserver;
import java.awt.MediaTracker;
import java.net.MalformedURLException;
import java.net.URL;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.util.convert.*;

/**
 * ImageWidget ist die Basisklasse aller Widgets, die ein Bild enthalten
 * k�nnen. Am Ende der paintWidget()-Methode wird die Methode paintImage()
 * aufgerufen, die standardm��ig das Bild �ber den gesamten Paint-Bereich
 * gestreckt ausgibt.
 *
 * @version $Revision: 1.34 $
 * @see Widget
 **/
public class ImageWidget extends BorderWidget {
    private final static boolean DEBUG = false;
    public final static String ATTR_IMAGE_URL = "image";
    public final static String ATTR_IMAGE_DATA = "embedded";
    protected Image image = null;
    protected Object imgData = null;
    protected URL imageURL;
    protected boolean scaleToFit = true;

    public ImageWidget() {
        super();
    }

    public ImageWidget( WidgetModel model ) {
        super( model );
    }

    public boolean isResizeable() {
        return scaleToFit;
    }

    public WidgetModifier getResizeModifier() {
        if ( isResizeable() )
            return super.getResizeModifier();
        else
            return getMoveModifier();
    }

    /**
     * Dekodiert ein Inline-Image und zeigt dieses an.
     *
     * @param data die <code>Daten des Bildes</code>
     **/
    public boolean setInlineImage( String data ) {
        if ( data==null )
            removeImage();
        else {
            SimpleBinDecoder bd = new SimpleBinDecoder();
            byte[] bytes = bd.decode( data );
            Image img;
            try {
                img = getToolkit().createImage( bytes );
            } catch ( Exception e ) {
                return false;
            }
            setImg( img );
        }
        return true;
    }
    
    /**
     * Legt durch die �bergebene URL das anzuzeigende Bild fest.
     *
     * @param url die <code>URL</code> des Bildes
     **/
    public boolean setImage( URL url ) {
        if ( url==null ) {
            removeImage();
            return false;
        } else {
            Image img = loadImage( url );
            imageURL = url;
            setImg( img );
        }
        return true;
    }

    protected void setImg( Image img ) {
        if ( img!=null ) {
            image = img;
            if ( !scaleToFit ) {
                int iw = image.getWidth( this );
                int ih = image.getHeight( this );
                int dw = (int)getWidth();
                int dh = (int)getHeight();
                if ( DEBUG )
                    System.out.println( "Widget: "+getName()
                                        +" iw="+iw+" ih="+ih
                                        +" dw="+dw+" dh="+dh );
                if ( (iw>=0 && ih>=0) && (iw!=dw || ih!=dh) ) {
                    Command cmd = getResizeCommand( model,
                                                    (double)iw,
                                                    (double)ih );
                    cmd.execute( null );
                }
            }
            repaint();
        }
    }

    public boolean imageUpdate( Image img, int infoflags,
                                int x, int y, int width, int height ) {
        boolean retval = super.imageUpdate( img, infoflags, x, y, width, height );

        if ( image!=img )
            return retval;

        if ( (infoflags & (ImageObserver.WIDTH|ImageObserver.HEIGHT))==0 )
            return retval;
        
        if ( !scaleToFit ) {
            int w = (int)getWidth();
            int h = (int)getHeight();
            if ( width!=w || height!=h ) {
                if ( DEBUG )
                    System.out.println( "Widget: "+getName()
                                        +" imageUpdate: w="+width+" h="+height );
                Command cmd = getResizeCommand( model, (double)width, (double)height );
                cmd.execute( null );
            }
        }

        return retval;
    }

    /**
     * Der �bergebene Dateiname gibt die Position des Bildes im
     * lokalen Dateisystem an
     *
     * @param filename der <code>String</code> mu� ein g�ltiger
     *        Pfadname sein
     **/
    public void setImage( String filename ) {
        try {
            setImage( new URL( "file", "localhost", filename ) );
        } catch( MalformedURLException e ) {
            EventLog.out.put( EventLog.WARN, this, e );
        }
    }

    /**
     * Entfernt das Bild aus dem Widget
     **/
    public void removeImage() {
        image = null;
        imageURL = null;
        repaint();
    }

    /**
     * Gibt das aktuell definierte Bild des Widgets zur�ck oder
     * <code>null</code> wenn keines definiert wurde
     *
     * @return ein <code>Image</code>
     **/
    public Image getImage() {
        return image;
    }

    protected Image loadImage( URL url ){
        Image img;
        try {
            img = getToolkit().getImage( url );
        } catch ( Exception e ) {
            return null;
        }
        MediaTracker tracker = new MediaTracker( ImageWidget.this );
        tracker.addImage( img, 0 );
        try {
            tracker.waitForID( 0 );
        } catch ( InterruptedException e ) {
            return null;
        }
        return tracker.isErrorID( 0 )?null:img;
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if ( pd == null )
            pd = new PropertyDialog( model );
        PropertyDialogSheet s = new ImageDialogSheet( pd, LT( "Image" ) );
        pd.addSheet( s );
        return pd;
    }
		
    /**
     * Wird bei der Abarbeitung von paint() nach paintComponent()
     * aufgerufen und kann �berschrieben werden, wenn die Darstellung
     * des Bildes angepa�t werden soll
     *
     * @param g der <code>Graphics</code>-Kontext
     **/
    public void paintImage( Graphics g ) {
        Graphics2D g2d = (Graphics2D) g;
        Composite comp = null;
        if ( color!=null ) {
            int alpha = color.getAlpha();
            if ( alpha<255 ) {
                float a = alpha/255.0f;
                comp = g2d.getComposite();
                AlphaComposite ac = AlphaComposite.getInstance( AlphaComposite.SRC_OVER, a );
                g2d.setComposite( ac );
            }
        }
        if ( scaleToFit ) {
            java.awt.geom.Point2D size = getPaintDimension();
            int dw = (int)size.getX();
            int dh = (int)size.getY();
            int iw = image.getWidth( this) ;
            int ih = image.getHeight( this );
            g2d.drawImage( image, 0, 0, dw-1, dh-1, 0, 0, iw-1, ih-1, this );
        } else
            g2d.drawImage( image, 0, 0, this );
        if ( comp!=null )
            g2d.setComposite( comp );
    }

    protected void paintWidget( Graphics g ) {
        if ( image!=null )
            paintImage( g );
        super.paintWidget( g );
    }

    protected void update( Observable o ) {
        super.update( o );
        scaleToFit = model.getBoolean( "scale", true );
        String img = model.getString( ATTR_IMAGE_DATA, null );
        if ( img!=null ) {
            if ( imgData!=img ) {
                imgData = img;
                if ( !setInlineImage( img ) ) {
                    URL url = model.getURL( ATTR_IMAGE_URL );
                    if ( imageURL!=url )
                        setImage( url );
                }
            }
        } else {
            URL url = model.getURL( ATTR_IMAGE_URL );
            if ( imageURL!=url )
                setImage( url );
        }
    }
}
