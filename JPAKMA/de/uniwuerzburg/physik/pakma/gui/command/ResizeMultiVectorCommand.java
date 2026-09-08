//
//  ResizeMultiVectorCommand.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon May 08 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import java.awt.geom.Point2D;


/**
 * ResizeMultiVectorCommand
 *
 * Setzt Start- und Endpunkt der Basislinie des MultiVectorWidgets.
 *
 * Soll einer der beiden Punkte unver�ndert bleiben, darf das entsprechende
 * Argument <code>null</code> sein.
 *
 * @version $Revision: 1.2 $
 **/

public class ResizeMultiVectorCommand extends TransformCoordinateCommandBase {
    private Point2D from = null;
    private Point2D to = null;

    public ResizeMultiVectorCommand( WidgetModel model, Point2D from, Point2D to ) {
        super( model );
        this.from = from;
        this.to = to;
    }

    protected void doIt() {
        Point2D oldFrom = null;
        Point2D oldTo = null;
        if ( from!=null )
            oldFrom = new Point2D.Double( model.getDouble( MultiVectorWidget.ATTR_FROM_X ),
                                          model.getDouble( MultiVectorWidget.ATTR_FROM_Y ) );
        if ( to!=null )
            oldTo = new Point2D.Double( model.getDouble( MultiVectorWidget.ATTR_TO_X ),
                                        model.getDouble( MultiVectorWidget.ATTR_TO_Y ) );
        if ( hasTrafo() ) {
            if ( from!=null )
                from = getTrafo().transformToScreen( from );
            if ( to!=null )
                to = getTrafo().transformToScreen( to );
        }
        model.beginTransaction();
        try {
            if ( from!=null ) {
                model.setDouble( MultiVectorWidget.ATTR_FROM_X, from.getX() );
                model.setDouble( MultiVectorWidget.ATTR_FROM_Y, from.getY() );
                from = oldFrom;
            }
            if ( to!=null ) {
                model.setDouble( MultiVectorWidget.ATTR_TO_X, to.getX() );
                model.setDouble( MultiVectorWidget.ATTR_TO_Y, to.getY() );
                to = oldTo;
            }
        } finally {
            model.endTransaction();
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Move MultiVectorWidget";
    }
}


