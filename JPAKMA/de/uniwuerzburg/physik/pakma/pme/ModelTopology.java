//
//  ModelTopology.java
//  jpakma
//
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme;

import java.awt.Point;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.PMConsistencyDialog;


public class ModelTopology {
    public PMConnectionTable ListVector = new PMConnectionTable();
    //Funktionsgr��en
    public PMModelsList ListOfPMFunctionModels = new PMModelsList();
    //Ver�nderungsgr��en
    public PMModelsList ListOfPMVariationModels = new PMModelsList();
    //Sammelgr��en
    public PMModelsList ListOfPMCumulateModels = new PMModelsList();
    //Wert�bernahmen
    public PMModelsList ListOfPMAdoptModels = new PMModelsList();
    //Konstanten
    public PMModelsList ListOfPMConstantModels = new PMModelsList();
    //Messwert
    public PMModelsList ListOfPMMeasureModels = new PMModelsList();
    //Steuerwert
    public PMModelsList ListOfPMSteerModels = new PMModelsList();
    //Ausl�ser
    public PMModelsList ListOfPMTriggerModels = new PMModelsList();

    public PMWMTimeVector PMWMTimeList = new PMWMTimeVector();
    public int maxTime;


    public ModelTopology( Document doc ) {
        buildLists( doc );
    }

    /**
     * Erzeugt die Listen mit den verschiedenen Objekttypen
     **/
    private void buildLists( Document doc ) {
        // Verkn�pfungstabelle erstellen immer nur From-To-Verweise
        ListVector.build( doc );
        // System.out.println( "ListVector okay" );

        // WidgetModel-Listen erstellen mit tiefreichenden Abh�ngigkeiten
        Point PError = ListVector.buildLists();

        if ( (PError.x + PError.y) > 0 ) {
            System.out.println( "Zirkelschl�sse: "+PError.x
                                +" Zeitinkonsistenzen: "+PError.y );
            PMConsistencyDialog mb = new PMConsistencyDialog( PError.x,
                                                              PError.y, 0, 0 );
        }
        // Liste mit allen PM-Gr��en erstellen
        ListOfPMFunctionModels.build( doc, "PMFunctionWidget" );
        ListOfPMVariationModels.build( doc, "PMVariationWidget" );
        ListOfPMCumulateModels.build( doc, "PMCumulateWidget" );
        ListOfPMAdoptModels.build(doc, ListVector, "PMAdoptWidget" );
        ListOfPMConstantModels.build( doc, "PMConstantWidget" );
        ListOfPMMeasureModels.build( doc, "PMMeasureWidget" );
        ListOfPMSteerModels.build( doc, "PMSteerWidget" );
        ListOfPMTriggerModels.build( doc, "PMTriggerWidget" );

        //Liste der Funktionsgr��en sortieren
        ListOfPMFunctionModels.sort( ListVector );

        //Liste f�r Zeitindizes erstellen und Maximum berechnen
        maxTime = PMWMTimeList.build( doc, ListVector );
    }
}
