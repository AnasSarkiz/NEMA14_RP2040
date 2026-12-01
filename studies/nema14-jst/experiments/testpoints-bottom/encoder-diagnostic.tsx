/** Mechanical diagnostic only: obtain the optional encoder's native bottom CAD transform. */
import React from 'react'
import {SupplierPart} from '../../src/supplier-parts'
export default function Encoder(){return <board width={35} height={35} layers={4} thickness={1.6}><SupplierPart name="U_ENCODER" layer="bottom" pcbX={0} pcbY={0} pcbRotation={0}/></board>}
