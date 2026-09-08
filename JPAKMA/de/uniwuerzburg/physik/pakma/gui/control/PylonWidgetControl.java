package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 *
 * @version $Revision: 1.2 $
 **/

public class PylonWidgetControl extends WidgetDesignControl {

    protected Command getMoveCmd( WidgetModifier mod, Rectangle rect ) {
        Command cmd;
        if ( mod.getWidget() instanceof PylonWidget ) {
            PylonWidget pw = (PylonWidget)mod.getWidget();
            Point p;
            if ( rect!=null )
                p = new Point( (int)(rect.getX()+rect.getWidth()/2),
                               (int)(rect.getY()+rect.getHeight()/2)
                               );
            else
                p = null;
            cmd = new MovePylonWidgetCommand( mod.getModel(),
                                              pw.getKey(), p );
        } else
            cmd = null;
        return cmd;
    }
}
