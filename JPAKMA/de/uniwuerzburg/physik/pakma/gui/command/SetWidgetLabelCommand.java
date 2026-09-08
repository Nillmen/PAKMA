package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 * Describe class <code>SetWidgetLabelCommand</code> here.
 *
 * @version $Revision: 1.3 $
 * @see Command
 **/

public class SetWidgetLabelCommand extends Command {
    private WidgetModel model;
    private String text;
    private int position;

    public SetWidgetLabelCommand( WidgetModel model, 
                                  String text, int position ) {
        this.model = model;
        this.text = text;
        this.position = position;
    }

    protected void doIt() {
        String attr;
        switch ( position ) {
        case LabeledWidget.TOP:
            attr = LabeledWidget.ATTR_TOP_LABEL; break;
        case LabeledWidget.BOTTOM:
            attr = LabeledWidget.ATTR_BOTTOM_LABEL; break;
        case LabeledWidget.LEFT:
            attr = LabeledWidget.ATTR_LEFT_LABEL; break;
        case LabeledWidget.RIGHT:
            attr = LabeledWidget.ATTR_RIGHT_LABEL; break;
        default:
            return;
        }
        String oldText = model.getString( attr );
        model.setString( attr, text );
        text = oldText;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Set widget label";
    }
}



