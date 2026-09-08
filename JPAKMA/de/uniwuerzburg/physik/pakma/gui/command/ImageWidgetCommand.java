package de.uniwuerzburg.physik.pakma.gui.command;

import java.net.URL;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.ImageWidget;
import de.uniwuerzburg.physik.pakma.util.convert.*;


/**
 * Describe class <code>ImageWidgetCommand</code> here.
 *
 * @version $Revision: 1.7 $
 * @see Command
 **/

public class ImageWidgetCommand extends Command {
    private URL image;
    private WidgetModel model;
    private boolean embed;

    public ImageWidgetCommand( WidgetModel model, URL image ) {
        this( model, image, false );
    }

    public ImageWidgetCommand( WidgetModel model, URL image, boolean embed ) {
        this.model = model;
        this.image = image;
        this.embed = embed;
        //System.out.println( "url="+image+" embed="+embed );
    }

    protected void doIt() {
        URL theURL = model.getURL( WidgetModel.ATTR_IMAGE );
        if ( image!=null )
            model.setURL( WidgetModel.ATTR_IMAGE, image );
        else
            model.remove( WidgetModel.ATTR_IMAGE );

        boolean prevEmbed = model.contains( ImageWidget.ATTR_IMAGE_DATA );
        if ( embed ) {
            if ( image==null )
                model.remove( ImageWidget.ATTR_IMAGE_DATA );
            else {
                try {
                    SimpleBinEncoder be = new SimpleBinEncoder();
                    model.put( ImageWidget.ATTR_IMAGE_DATA, be.encode( image ) );
                } catch ( Exception e ) {
                    model.remove( ImageWidget.ATTR_IMAGE_DATA );
                }
            }
        } else
            model.remove( ImageWidget.ATTR_IMAGE_DATA );

        embed = prevEmbed;
        image = theURL;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Set widget image";
    }
}



