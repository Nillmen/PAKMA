package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.util.*;
import javax.swing.*;
import javax.swing.border.*;
import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

public class PMAdoptDialog extends PMAbstractDialog {
    WidgetModel wm;
    private JLabel
        label1 = new JLabel( LT( "Description" ) ),
        label2 = new JLabel( LT( "Input" ) ),
        label3 = new JLabel( LT( "Output" ) ),
        lWertuebernahme = new JLabel( LT( "WertUebernahme1" ) ), // !!!!
        lEingang = new JLabel( LT( "Not connected" ) ),
        lAusgang = new JLabel( LT( "Not connected" ) );
    private JTextField
        editBeschreibung = new JTextField(),
        editBedingung = new JTextField();
    private JPanel
        pAllgemein = new JPanel(),
        pTrigger = new JPanel();
    private JRadioButton
        rbTrigger = new JRadioButton( LT( "Via trigger" ), true ),
        rbCondition = new JRadioButton( LT( "Condition" ), false ),
        rb1 = new JRadioButton( "1", true ),
        rb2 = new JRadioButton( "2", false ),
        rb3 = new JRadioButton( "3", false ),
        rb4 = new JRadioButton( "4", false );
    private ButtonGroup
        bgRadios = new ButtonGroup(),
        bgTrigger = new ButtonGroup();
    private GridBagLayout
        gblAllgemein = new GridBagLayout(),
        gblTrigger = new GridBagLayout();
    private GridBagConstraints
        c = new GridBagConstraints();
    private Container
        pMain = null;

    /**
     * Die Breiten- und H�henangaben im Konstruktor sind f�r die RadioButtons,
     * die die Gr��e des in JVisEdit angezeigten Symbols darstellen.
     **/
    public PMAdoptDialog( int sWidth, int sHeight,
                          int mWidth, int mHeight,
                          int lWidth, int lHeight,
                          WidgetModel wm )
    {
        super( sWidth, sHeight, mWidth, mHeight, lWidth, lHeight, wm );
        this.wm = wm;
        initMainPane();
        pack();
        setAllValues();
    }

    /**
     * Diese Methode erzeugt die GuiElemente auf dem Haupt-Panel.
     **/
    public void initMainPane() {
        pMain = this.getMainPane();
        pMain.setLayout(new BoxLayout(pMain, BoxLayout.Y_AXIS) );
        pMain.add(pAllgemein);

        lWertuebernahme.setBackground(Color.white);
        lWertuebernahme.setOpaque(true);
        lEingang.setBackground(Color.white);
        lEingang.setOpaque(true);
        lAusgang.setBackground(Color.white);
        lAusgang.setOpaque(true);

        pTrigger.setLayout(gblTrigger);
        pTrigger.add(rbTrigger, new GridBagConstraints( 0, 0, 4, 1, 1.0, 0.0,
                                                        GridBagConstraints.NORTHWEST,
                                                        GridBagConstraints.NONE,
                                                        new Insets(20, 5, 0, 5), 0, 0) );
        pTrigger.add(rb1, new GridBagConstraints(0, 1, 1, 1, 0.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 25, 0, 5), 0, 0));
        pTrigger.add(rb2, new GridBagConstraints(1, 1, 1, 1, 0.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 25, 0, 5), 0, 0));
        pTrigger.add(rb3, new GridBagConstraints(2, 1, 1, 1, 0.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 25, 0, 5), 0, 0));
        pTrigger.add(rb4, new GridBagConstraints(3, 1, 1, 1, 0.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 25, 0, 5), 0, 0));
        pTrigger.add(rbCondition, new GridBagConstraints(4, 0, 1, 1, 4.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(20, 0, 0, 5), 0, 0));
        pTrigger.add(editBedingung, new GridBagConstraints(4, 1, 1, 1, 0.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.HORIZONTAL, new Insets(5, 25, 0, 5), 0, 0));
        pTrigger.add(new JPanel(), new GridBagConstraints(0, 2, 5, 1, 1.0, 1.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.HORIZONTAL, new Insets(0, 0, 0, 0), 0, 0));


        pAllgemein.setLayout(gblAllgemein);
		pAllgemein.setBorder(new TitledBorder( LT( "General options" ) ) );
        pAllgemein.add(lWertuebernahme, new GridBagConstraints(0, 0, 1, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 5, 0, 10), 0, 0));
        pAllgemein.add(label2, new GridBagConstraints(1, 0, 1, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 10, 0, 5), 0, 0));
        pAllgemein.add(label1, new GridBagConstraints(0, 1, 1, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(20, 5, 0, 10), 0, 0));
        pAllgemein.add(lEingang, new GridBagConstraints(1, 1, 1, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 10, 0, 5), 0, 0));
        pAllgemein.add(editBeschreibung, new GridBagConstraints(0, 2, 1, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.HORIZONTAL, new Insets(5, 5, 0, 10), 0, 0));
        pAllgemein.add(label3, new GridBagConstraints(1, 2, 1, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 10, 0, 5), 0, 0));
        pAllgemein.add(lAusgang, new GridBagConstraints(1, 3, 1, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.NONE, new Insets(5, 10, 0, 5), 0, 0));
        pAllgemein.add(pTrigger, new GridBagConstraints(0, 4, 2, 1, 1.0, 0.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.BOTH, new Insets(5, 5, 0, 5), 0, 0));
        pAllgemein.add(new JPanel(), new GridBagConstraints(0, 5, 2, 1, 1.0, 1.0
                        ,GridBagConstraints.NORTHWEST, GridBagConstraints.BOTH, new Insets(5, 5, 0, 5), 0, 0));

        bgRadios.add(rbTrigger);
        bgRadios.add(rbCondition);

        bgTrigger.add(rb1);
        bgTrigger.add(rb2);
        bgTrigger.add(rb3);
        bgTrigger.add(rb4);

		// ActionListener f�r die RadioButtons erzeugen und hinzuf�gen
        editBedingung.setEnabled( rbCondition.isSelected() );
        rb1.setEnabled( rbTrigger.isSelected() );
        rb2.setEnabled( rbTrigger.isSelected() );
        rb3.setEnabled( rbTrigger.isSelected() );
        rb4.setEnabled( rbTrigger.isSelected() );

		ActionListener alEnableEdit = new ActionListener(){
        public void actionPerformed(ActionEvent e)
                  {
                    editBedingung.setEnabled( rbCondition.isSelected() );
                    rb1.setEnabled( rbTrigger.isSelected() );
                    rb2.setEnabled( rbTrigger.isSelected() );
                    rb3.setEnabled( rbTrigger.isSelected() );
                    rb4.setEnabled( rbTrigger.isSelected() );
                  }
                };
        rbCondition.addActionListener(alEnableEdit);
        rbTrigger.addActionListener(alEnableEdit);
	}

        /**
         * Schreibt die Werte ins Model zur�ck
         */
	public void getAllValues()
	{
          wm.setString( PMWidget.ATTR_DESCRIPTION  , editBeschreibung.getText());
          wm.setString( PMWidget.ATTR_ADOPT_CONDITION , editBedingung.getText());

          wm.setDisplayName( lWertuebernahme.getText());
          wm.setString(PMWidget.ATTR_ADOPT_IN, lEingang.getText());
          wm.setString(PMWidget.ATTR_ADOPT_OUT, lAusgang.getText());

       	  if (rbSizeSmall.isSelected() == true) model.setInt( PMWidget.ATTR_SYMBOL_SIZE , 0);
       		else if (rbSizeMedium.isSelected() == true) model.setInt( PMWidget.ATTR_SYMBOL_SIZE , 1);
       		else if (rbSizeLarge.isSelected() == true) model.setInt( PMWidget.ATTR_SYMBOL_SIZE , 2);

          if (rbTrigger.isSelected() == true) wm.setInt(PMWidget.ATTR_ADOPT_MODE, 0);
          else if (rbCondition.isSelected() == true) wm.setInt(PMWidget.ATTR_ADOPT_MODE, 1);

          if (rb1.isSelected() == true) wm.setInt(PMWidget.ATTR_ADOPT_TRIGGER, 0);
          else if (rb2.isSelected() == true) wm.setInt(PMWidget.ATTR_ADOPT_TRIGGER, 1);
          else if (rb3.isSelected() == true) wm.setInt(PMWidget.ATTR_ADOPT_TRIGGER, 2);
          else if (rb4.isSelected() == true) wm.setInt(PMWidget.ATTR_ADOPT_TRIGGER, 3);
		  
		  
		  
          widgetUpdate ( wm );		  
	}

        /**
         * Liest die Werte aus dem Model und weist sie den GuiElementen zu.
         */
	public void setAllValues()
	{
          editBeschreibung.setText( wm.getString( PMWidget.ATTR_DESCRIPTION ) );
          editBedingung.setText( wm.getString( PMWidget.ATTR_ADOPT_CONDITION ) );

          lWertuebernahme.setText( wm.getDisplayName()  );
					
		  WidgetModel wmTo = getToWM ( wm );
		  if (wmTo != null) {
				lAusgang.setText( wmTo.getDisplayName() );
		  }

		  WidgetModel wmFrom = getFromWM ( wm );
		  if (wmFrom != null) {
		  	lEingang.setText( wmFrom.getDisplayName() );
		  }
		  
          switch ( wm.getInt( PMWidget.ATTR_SYMBOL_SIZE ) )
          {
            case 0: rbSizeSmall.setSelected(true); break;
            case 1: rbSizeMedium.setSelected(true); break;
            case 2: rbSizeLarge.setSelected(true); break;
          }
		  
          switch ( wm.getInt(PMWidget.ATTR_ADOPT_MODE) )
          {
            case 0: rbTrigger.setSelected(true); break;
            case 1: rbCondition.setSelected(true); break;
          }
          switch ( wm.getInt(PMWidget.ATTR_ADOPT_TRIGGER) )
          {
            case 0: rb1.setSelected(true); break;
            case 1: rb2.setSelected(true); break;
            case 2: rb3.setSelected(true); break;
            case 3: rb4.setSelected(true); break;
          }
          editBedingung.setEnabled( rbCondition.isSelected() );
          rb1.setEnabled( rbTrigger.isSelected() );
          rb2.setEnabled( rbTrigger.isSelected() );
          rb3.setEnabled( rbTrigger.isSelected() );
          rb4.setEnabled( rbTrigger.isSelected() );
		  
	}
	
	private WidgetModel getToWM (WidgetModel wm){
		Document doc = wm.getDocument ();	 
		WidgetModel wmr = null;
        int j=0;
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
                String key = (String)i.next();
                Model m = doc.get( key );
                if ( !(m instanceof WidgetModel) )
                              continue;
                WidgetModel wm2 = (WidgetModel)doc.get( key );
                if (WidgetFactory.getPrototype(wm2.getClassName()) instanceof ConnectionWidget) {
                    /*
                    * Das WidgetModel herausbekommen, von dem der Pfeil ausgeht und
                    * das To-WidgetModel in die Liste des FromWidgetModel einzutragen
                    */
                    String from = wm2.getString( "from" );
                    String fromWidgetKey =from.substring(0,from.indexOf("@"));
                    WidgetModel wmFrom = (WidgetModel)doc.get( fromWidgetKey );
                    if (wmFrom != null) {
                        if (wmFrom == wm) {
                            String to = wm2.getString( "to" );
                            String toWidgetKey =to.substring(0,to.indexOf("@"));
                            WidgetModel wmTo = (WidgetModel)doc.get( toWidgetKey );
                            if (wmTo != null)  wmr = wmTo;
                        }

                    }

                }

        }
        return wmr;
					
	}
	
	private WidgetModel getFromWM (WidgetModel wm){
		Document doc = wm.getDocument ();	 
		WidgetModel wmr = null;
	    int j=0;
	    Iterator i = doc.getIterator();
	    while ( i.hasNext() ) {
	            String key = (String)i.next();
	            Model m = doc.get( key );
	            if ( !(m instanceof WidgetModel) )
	                          continue;
	            WidgetModel wm2 = (WidgetModel)doc.get( key );
	            if (WidgetFactory.getPrototype(wm2.getClassName()) instanceof ConnectionWidget) {
	                /*
	                * Das WidgetModel herausbekommen, von dem der Pfeil ausgeht und
	                * das To-WidgetModel in die Liste des FromWidgetModel einzutragen
	                */
	                String from = wm2.getString( "to" );
	                String fromWidgetKey =from.substring(0,from.indexOf("@"));
	                WidgetModel wmFrom = (WidgetModel)doc.get( fromWidgetKey );
	                if (wmFrom != null) {
	                    if (wmFrom == wm) {
	                        String to = wm2.getString( "from" );
	                        String toWidgetKey =to.substring(0,to.indexOf("@"));
	                        WidgetModel wmTo = (WidgetModel)doc.get( toWidgetKey );
	                        if (wmTo != null)  wmr = wmTo;
	                    }

	                }

	            }

	    }
	    return wmr;					
	}


}

