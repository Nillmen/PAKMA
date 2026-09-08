package de.uniwuerzburg.physik.pakma.gui.widget;

import javax.swing.AbstractButton;
import javax.swing.JRadioButton;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;

public class ChoiceWidget extends ButtonGroupWidget {
    public ChoiceWidget() {
        super();
    }

    public ChoiceWidget( WidgetModel model ) {
        super( model );
    }

    protected AbstractButton createButton( String label ) {
        return new JRadioButton( label );
    }

    public String createSampleLabel( int id ) {
        return Application.LT( "Choice" )+" "+id;
    }

    protected void processButtonAction( int id, boolean selected ) {
        getModel().setInt( ATTR_VALUE, id );
    }

    protected void selectButtons( int value ) {
        AbstractButton b = getButton( value );
        if ( b!=null )
            b.setSelected( true );
    }
}
