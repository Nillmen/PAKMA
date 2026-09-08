package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>ColorWidgetCommand</code> here.
 *
 * @version $Revision: 1.3 $
 * @see Command
 **/

public class ColorWidgetCommand extends Command {
    private Color color;
    private WidgetModel model;

    public ColorWidgetCommand( WidgetModel model, Color color ) {
        this.model = model;
        this.color = color;
    }

    protected void doIt() {
        Color oldColor = model.getColor( WidgetModel.ATTR_COLOR ); 
        model.setColor( WidgetModel.ATTR_COLOR, color ); 
        color = oldColor;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Color widget";
    }
}



