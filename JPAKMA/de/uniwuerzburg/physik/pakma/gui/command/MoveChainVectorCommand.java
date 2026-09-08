//
//  MoveChainVectorCommand.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon May 09 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import java.awt.geom.Point2D;


/**
 * MoveChainVectorCommand
 *
 * Setzt den Fu�punkt des ChainVectorWidgets.
 *
 * @version $Revision: 1.3 $
 **/

public class MoveChainVectorCommand extends TransformCoordinateCommandBase {
    private Point2D pos;

    public MoveChainVectorCommand( WidgetModel model, Point2D pos ) {
        super( model );
        this.pos = pos;
    }

    protected void doIt() {
        Point2D p = new Point2D.Double( model.getDouble( ChainVectorWidget.ATTR_POS_X ),
                                        model.getDouble( ChainVectorWidget.ATTR_POS_Y ) );
        if ( hasTrafo() )
            pos = getTrafo().transformToScreen( pos );
        model.beginTransaction();
        try {
            if ( pos!=null ) {
                model.setDouble( ChainVectorWidget.ATTR_POS_X, pos.getX() );
                model.setDouble( ChainVectorWidget.ATTR_POS_Y, pos.getY() );
            }
        } finally {
            model.endTransaction();
        }
        pos = p;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Move ChainVectorWidget";
    }
}


