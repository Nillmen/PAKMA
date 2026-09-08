package de.uniwuerzburg.physik.pakma.gui.widget;

import de.uniwuerzburg.physik.pakma.model.*;

public class PreviewPMWidget extends PreviewWidget {
    public PreviewPMWidget() {
        super();
    }

    public PreviewPMWidget( WidgetModel model ) {
        super( model );
    }
        
    protected String getSelector() {
        return "PM";
    }
}
