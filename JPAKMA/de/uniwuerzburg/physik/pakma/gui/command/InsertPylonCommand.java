package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.ConnectionWidget;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * @version $Revision: 1.5 $
 **/

public class InsertPylonCommand extends Command {
    protected WidgetModel model;
    protected String key;
    protected Point2D pos;

    public InsertPylonCommand( WidgetModel model, String key,
                               Point2D pos ) {
        this.model = model;
        this.key = key;
        this.pos = pos;
    }

    protected void doIt() {
        Point2D prev = model.getPoint( key );
        if ( pos!=null ) {
            int i = ConnectionWidget.getViaIndex( key );
            if ( i>=0 ) {
                int count = model.getInt( ConnectionWidget.ATTR_VIA_COUNT );
                if ( i>=count )
                    count = i;
                model.beginTransaction();
                Object item = model.get( key );
                while ( i<count ) {
                    String k = ConnectionWidget.makeViaKey( ++i );
                    Object tmp = model.get( k );
                    model.put( k, item );
                    item = tmp;
                }
                model.put( key, pos );
                model.setInt( ConnectionWidget.ATTR_VIA_COUNT, count+1 );
                model.endTransaction();
            }
        }
        pos = prev;
    }

    protected void undoIt() {
        pos = model.getPoint( key );
        if ( pos!=null ) {
            int i = ConnectionWidget.getViaIndex( key );
            if ( i>=0 ) {
                int count = model.getInt( ConnectionWidget.ATTR_VIA_COUNT );
                model.beginTransaction();
                String item = key;
                while ( i<count-1 ) {
                    String tmp = ConnectionWidget.makeViaKey( ++i );
                    model.put( item, model.get( tmp ) );
                    item = tmp;
                }
                model.remove( item );

                if ( count==1 )
                    model.remove( ConnectionWidget.ATTR_VIA_COUNT );
                else
                    model.setInt( ConnectionWidget.ATTR_VIA_COUNT, count-1 );
                model.endTransaction();
            }
        }
    }

    public String getDescription() {
        return "Insert Pylon";
    }
}

