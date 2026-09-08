//
//  EditWidget.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Wed Nov 19 2003.
//  Copyright (c) 2003 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.Observable;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


public class EditWidget extends InteractiveWidgetBase {
    public EditWidget() {
        super();
    }
    
    public EditWidget( WidgetModel model ) {
        super( model );
    }
    
    protected void addInteractiveWidgetDialogSheets( PropertyDialog dlg ) {
    }			
    
    protected void setup() {
        super.setup();
        add( setInteractiveComponent( new JTextField( getText() ) ) );
        getTextField().addActionListener( new EditWidgetListener() );
    }
    
    protected void setText( String str ) {
        if ( getModel()!=null )
            getModel().setString( ATTR_VALUE, str );
    }
    
    protected String getText() {
        if ( getModel()!=null )
            return getModel().getString( ATTR_VALUE, null );
        else
            return null;
    }

    protected void update( Observable o ) {
        super.update( o );
        JTextField tf = getTextField();
        if ( tf!=null ) {
            String text = getText();
            if ( text==null && tf.getText()!=null )
                tf.setText( null );
            else if ( text!=null ) {
                if ( text!=tf.getText() )
                    tf.setText( text );
            }
        }
    }
    
    protected JTextField getTextField() {
        return (JTextField)getInteractiveComponent();
    }
    
    private class EditWidgetListener implements ActionListener {
        public void actionPerformed( ActionEvent evt ) {
            String text = getTextField().getText();
            setText( text );
        }
    }
}
