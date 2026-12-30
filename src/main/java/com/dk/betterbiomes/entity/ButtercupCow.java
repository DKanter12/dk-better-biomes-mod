package com.dk.betterbiomes.entity;

import com.dk.betterbiomes.item.ModItems;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Shearable;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.gameevent.GameEvent;
import org.jetbrains.annotations.Nullable;

/**
 * Лютиковая корова — по образцу ванильного муушрума (MushroomCow):
 * стрижка ножницами не оставляет «стриженое» состояние, а ПРЕВРАЩАЕТ
 * её в обычную корову с выпадением 3–5 лютиков.
 * Размножается лютиками (и, как все животные 1.20.1, пшеницей).
 */
public class ButtercupCow extends Cow implements Shearable {

    public ButtercupCow(EntityType<? extends ButtercupCow> entityType, Level level) {
        super(entityType, level);
    }

    // Лютик — корм для размножения; super = пшеница (Animal.isFood).
    @Override
    public boolean isFood(ItemStack stack) {
        return stack.is(ModItems.BUTTERCUP) || super.isFood(stack);
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        ItemStack itemStack = player.getItemInHand(hand);
        if (itemStack.is(Items.SHEARS) && this.readyForShearing()) {
            this.shear(SoundSource.PLAYERS);
            this.gameEvent(GameEvent.SHEAR, player);
            if (!this.level().isClientSide) {
                itemStack.hurtAndBreak(1, player, p -> p.broadcastBreakEvent(hand));
            }

            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }

        // super (Cow): ведро молока; Animal: корм/размножение.
        return super.mobInteract(player, hand);
    }

    @Override
    public void shear(SoundSource soundSource) {
        this.level().playSound(null, this, SoundEvents.MOOSHROOM_SHEAR, soundSource, 1.0F, 1.0F);
        if (!this.level().isClientSide()) {
            Cow cow = EntityType.COW.create(this.level());
            if (cow != null) {
                ((ServerLevel) this.level()).sendParticles(
                        ParticleTypes.EXPLOSION, this.getX(), this.getY(0.5), this.getZ(), 1, 0.0, 0.0, 0.0, 0.0);
                ((ServerLevel) this.level()).sendParticles(
                        ParticleTypes.COMPOSTER, this.getX(), this.getY(1.0), this.getZ(), 10, 0.5, 0.6, 0.5, 0.1);
                this.discard();
                cow.moveTo(this.getX(), this.getY(), this.getZ(), this.getYRot(), this.getXRot());
                cow.setHealth(this.getHealth());
                cow.yBodyRot = this.yBodyRot;
                if (this.hasCustomName()) {
                    cow.setCustomName(this.getCustomName());
                    cow.setCustomNameVisible(this.isCustomNameVisible());
                }

                if (this.isPersistenceRequired()) {
                    cow.setPersistenceRequired();
                }

                cow.setInvulnerable(this.isInvulnerable());
                cow.setAge(this.getAge());
                this.level().addFreshEntity(cow);

                // 3–5 лютиков, как у муушрума — отдельными сущностями.
                int drops = 3 + this.random.nextInt(3);
                for (int i = 0; i < drops; i++) {
                    this.level().addFreshEntity(new ItemEntity(
                            this.level(), this.getX(), this.getY(1.0), this.getZ(),
                            new ItemStack(ModItems.BUTTERCUP)));
                }
            }
        }
    }

    @Override
    public boolean readyForShearing() {
        return this.isAlive() && !this.isBaby();
    }

    @Nullable
    @Override
    public ButtercupCow getBreedOffspring(ServerLevel level, AgeableMob otherParent) {
        return new ButtercupCow(ModEntities.BUTTERCUP_COW, level);
    }
}
