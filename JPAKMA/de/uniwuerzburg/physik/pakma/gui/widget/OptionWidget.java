package de.uniwuerzburg.physik.pakma.gui.widget;

import javax.swing.AbstractButton;
import javax.swing.ButtonGroup;
import javax.swing.JCheckBox;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;

public class OptionWidget extends ButtonGroupWidget {
    public OptionWidget() {
        super();
    }

    public OptionWidget( WidgetModel model ) {
        super( model );
    }

    protected ButtonGroup createGroup() {
        return null;
    }

    public String createSampleLabel( int id ) {
        return Application.LT( "Option" )+" "+id;
    }

    protected AbstractButton createButton( String label ) {
        return new JCheckBox( label );
    }

    protected void processButtonAction( int id, boolean selected ) {
        int n = getModel().getInt( ATTR_VALUE );
        if ( selected )
            n |= 1<<(id-1);
        else
            n &= ~(1<<(id-1));
        getModel().setInt( ATTR_VALUE, n );
    }

    protected void selectButtons( int value ) {
        for ( int i=0; i<getButtonCount(); i++ ) {
            AbstractButton b = getButton( i+1 );
            if ( b!=null )
                b.setSelected( (value & (1<<i))!=0 );
        }
    }
}
